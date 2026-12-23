#!/usr/bin/env python3
"""
Fast Parallel Windows-Native OCR Engine for Scanned NSE Annual Reports
======================================================================
Finds image-only / scanned official PDFs in `data/pdf_reports/` (e.g., KAPC, WTK,
TPSE 2025, CARB 2019-2023, SASN 2024, SMER 2022-2023, CGEN scanned filings),
renders non-text pages with PyMuPDF, runs native Windows WinRT English OCR in
parallel, saves reusable per-PDF caches in `data/pdf_reports/ocr_cache/`, and
re-indexes them into `pdf_notes_index.db` with full Financial Statement Note detection.
"""

from __future__ import annotations

import json
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, List, Tuple

import pymupdf

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from engines.pdf_note_indexer import INDEX_DB_PATH, OCR_CACHE_DIR, PDF_DIR, get_pdf_indexer

WIN_OCR_PS = r'''
param([string]$Dir, [string]$OutJson)
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
})[0]
function Await($WinRtTask, $ResultType) {
    $asTask = $asTaskGeneric.MakeGenericMethod($ResultType)
    $netTask = $asTask.Invoke($null, @($WinRtTask))
    $netTask.Wait(-1) | Out-Null
    $netTask.Result
}
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics.Imaging, ContentType = WindowsRuntime]
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime]
$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
$results = @{}
foreach ($f in (Get-ChildItem $Dir -Filter "*.png" | Sort-Object Name)) {
    try {
        $pnum = [int]($f.BaseName -replace '^p_', '')
        $sf = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($f.FullName)) ([Windows.Storage.StorageFile])
        $stream = Await ($sf.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
        $dec = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
        $bmp = Await ($dec.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
        $res = Await ($engine.RecognizeAsync($bmp)) ([Windows.Media.Ocr.OcrResult])
        $lines = ($res.Lines | ForEach-Object { $_.Text }) -join "`n"
        $results["$pnum"] = $lines
        $stream.Dispose()
    } catch {
        $results["$pnum"] = ""
    }
}
$results | ConvertTo-Json -Depth 3 | Set-Content -Path $OutJson -Encoding UTF8
'''


def find_scanned_pdfs() -> List[Tuple[str, str, int, int]]:
    conn = sqlite3.connect(str(INDEX_DB_PATH))
    rows = conn.execute(
        """
        SELECT d.ticker, d.filename, d.page_count,
               SUM(CASE WHEN LENGTH(TRIM(p.content)) > 25 THEN 1 ELSE 0 END) AS txt_pages
        FROM indexed_pdfs d
        LEFT JOIN pdf_pages p ON p.filename = d.filename
        WHERE d.source_type = 'VERIFIED_OFFICIAL_PDF'
        GROUP BY d.filename
        HAVING txt_pages < d.page_count * 0.35
        ORDER BY d.ticker, d.filename
        """
    ).fetchall()
    conn.close()
    return [(r[0], r[1], int(r[2]), int(r[3])) for r in rows]


def ocr_single_pdf(pdf_path: Path, ps_script: Path, dpi: int = 185) -> Tuple[str, int, int, float]:
    t0 = time.time()
    OCR_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_file = OCR_CACHE_DIR / f"{pdf_path.name}.ocr.json"

    existing: Dict[str, str] = {}
    if cache_file.exists():
        try:
            existing = json.loads(cache_file.read_text(encoding="utf-8"))
        except Exception:
            existing = {}

    tmp = Path(tempfile.mkdtemp(prefix=f"ocr_{pdf_path.stem[:18]}_"))
    rendered = 0
    try:
        doc = pymupdf.open(str(pdf_path))
        total_pages = len(doc)
        for idx in range(total_pages):
            pno = idx + 1
            if str(pno) in existing and len(existing[str(pno)].strip()) > 20:
                continue
            txt = (doc[idx].get_text("text") or "").strip()
            if len(txt) >= 25:
                continue
            pix = doc[idx].get_pixmap(dpi=dpi, colorspace=pymupdf.csRGB)
            pix.save(str(tmp / f"p_{pno:04d}.png"))
            rendered += 1
        doc.close()

        if rendered > 0:
            out_json = tmp / "ocr_out.json"
            subprocess.run(
                [
                    "powershell",
                    "-NoProfile",
                    "-ExecutionPolicy",
                    "Bypass",
                    "-File",
                    str(ps_script),
                    "-Dir",
                    str(tmp),
                    "-OutJson",
                    str(out_json),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000),
            )
            if out_json.exists():
                new_data = json.loads(out_json.read_text(encoding="utf-8-sig"))
                for k, v in new_data.items():
                    if v and len(str(v).strip()) > 0:
                        existing[str(k)] = str(v)

        cache_file.write_text(json.dumps(existing, ensure_ascii=False), encoding="utf-8")
        non_empty = sum(1 for v in existing.values() if len(str(v).strip()) > 25)
        return pdf_path.name, rendered, non_empty, time.time() - t0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main() -> None:
    targets = find_scanned_pdfs()
    print(f"Found {len(targets)} scanned official PDFs needing OCR ({sum(t[2] for t in targets)} total pages).")
    if not targets:
        return

    OCR_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    ps_script = OCR_CACHE_DIR / "_win_ocr_worker.ps1"
    ps_script.write_text(WIN_OCR_PS, encoding="utf-8")

    t_start = time.time()
    completed = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {
            ex.submit(ocr_single_pdf, PDF_DIR / fn, ps_script, 185): (tk, fn, pc)
            for tk, fn, pc, _ in targets
        }
        for fut in as_completed(futs):
            tk, fn, pc = futs[fut]
            try:
                name, rendered, non_empty, secs = fut.result()
                completed.append((tk, name))
                print(f"  OCR OK | {tk:5s} | {name:46s} | ocr={rendered:3d}/{pc:3d}p | text={non_empty:3d}p | {secs:5.1f}s", flush=True)
            except Exception as exc:
                print(f"  OCR ERR| {tk:5s} | {fn:46s} | {exc}", flush=True)

    ps_script.unlink(missing_ok=True)

    print(f"\nOCR phase finished in {time.time() - t_start:.1f}s. Re-indexing {len(completed)} PDFs into SQLite FTS5...", flush=True)
    indexer = get_pdf_indexer()
    for tk, name in sorted(completed):
        res = indexer.index_single_pdf(PDF_DIR / name, ticker=tk, force=True)
        print(
            f"  IDX OK | {tk:5s} | {name:46s} | text_pages={res.get('text_pages', 0):3d}/{res.get('pages', 0):3d} | notes={res.get('detected_notes', 0):3d}",
            flush=True,
        )

    print(f"\nAll OCR + FTS5 indexing completed in {time.time() - t_start:.1f}s!")


if __name__ == "__main__":
    main()
