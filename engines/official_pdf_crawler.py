#!/usr/bin/env python3
"""
Validated 7-Year Official NSE Annual Report PDF Crawler (`official_pdf_crawler.py`)
===================================================================================
Crawls official public Investor Relations pages of NSE companies, discovers direct
Annual Report / Audited Financial Statement `.pdf` links (targeting 2019-2025 / 7 years),
downloads ONLY valid readable PDFs (verifying `%PDF-` magic header + pypdf page count >= 5),
and automatically indexes them into `pdf_notes_index.db` for verbatim page citations.
"""

from __future__ import annotations

import os
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Tuple

from engines.pdf_note_indexer import PDF_DIR, get_pdf_indexer

# Public Investor Relations report pages for major NSE counters
IR_REPORT_PAGES: Dict[str, List[str]] = {
    "KCB": [
        "https://kcbgroup.com/investors/financial-results/",
        "https://kcbgroup.com/download-centre/",
    ],
    "SCOM": [
        "https://www.safaricom.co.ke/investor-relations/financials/reports/annual-reports",
        "https://www.safaricom.co.ke/investor-relations/financials/reports/financial-results",
    ],
    "EQTY": [
        "https://equitygroupholdings.com/investor-relations/",
        "https://equitygroupholdings.com/investor-relations/financial-results/",
    ],
    "COOP": [
        "https://www.co-opbank.co.ke/investor-relations/financial-reports/",
        "https://www.co-opbank.co.ke/about-us/investor-relations/",
    ],
    "NCBA": [
        "https://ke.ncbagroup.com/investor-relations/",
        "https://ncbagroup.com/financial-results/",
    ],
    "DTK": [
        "https://dtbafrica.com/investor-relations/",
    ],
    "ABSA": [
        "https://www.absabank.co.ke/about-us/investor-relations/financial-results/",
    ],
    "SCBK": [
        "https://www.sc.com/ke/investor-relations/",
    ],
    "IMH": [
        "https://www.imbankgroup.com/investor-relations/financial-reports/",
    ],
    "SBIC": [
        "https://www.stanbicbank.co.ke/kenya/personal/about-us/investor-relations",
    ],
    "EABL": [
        "https://www.eabl.com/en/investors/annual-reports",
        "https://www.eabl.com/en/investors/financial-results",
    ],
    "BRIT": [
        "https://www.britam.com/investor-relations/annual-reports",
    ],
    "SASN": [
        "https://www.sasini.co.ke/investor-relations/",
        "https://www.sasini.co.ke/financial-reports/",
    ],
    "KEGN": [
        "https://www.kengen.co.ke/index.php/investors/reports.html",
    ],
    "KPLC": [
        "https://kplc.co.ke/annual-reports",
        "https://www.kplc.co.ke/investor-relations",
    ],
    "CTUM": [
        "https://centum.co.ke/investor-relations/",
    ],
    "KUKZ": [
        "https://www.kakuzi.co.ke/company-reports",
        "https://www.kakuzi.co.ke/investor-relations",
    ],
    "BAT": [
        "https://www.batkenya.com/investors-and-reporting/financial-sustainability-reports/",
    ],
    "BKG": [
        "https://bkgroup.rw/reporting-center",
    ],
    "CARB": [
        "https://carbacid.com/",
    ],
    "CIC": [
        "https://www.cicinsurancegroup.com/investor-relations/",
    ],
    "HFCK": [
        "https://hfcb.co.ke/investor-relations",
    ],
    "JUB": [
        "https://jubilee.group/investor-relations/annual-reports/",
        "https://jubilee.group/investor-relations/financial-reports/",
    ],
    "KAPC": [
        "https://www.williamsontea.com/",
    ],
    "KNRE": [
        "https://www.kenyare.co.ke/investor-relations/agm/annual-reports",
    ],
    "KPC": [
        "https://kpcweb-hvgah7bracfrg8ft.ukwest-01.azurewebsites.net/annual-reports/",
        "https://www.kpc.co.ke/investor-relations/ir-financials/",
    ],
    "LBTY": [
        "https://www.libertykenya.co.ke/investor-relations/financial-reports",
    ],
    "NMG": [
        "https://www.nationmedia.com/investor-relations/financial-reports/",
    ],
    "NSE": [
        "https://www.nse.co.ke/annual-reports/",
        "https://www.nse.co.ke/financial-results/",
    ],
    "SKL": [
        "https://skl.co.ke/investor-documents",
    ],
    "TOTL": [
        "https://totalenergies.ke/about-us/shareholder-information/financials",
    ],
    "BOC": [
        "https://www.boc.co.ke/our-business/investor-relations",
    ],
    "CRWN": [
        "https://www.crownpaints.co.ke/about?tab=report",
    ],
    "PORT": [
        "https://eastafricanportland.com/finance/reports",
    ],
    "CGEN": [
        "https://cargen.com/investor-relations/",
        "https://cargen.com/financial-reports/",
    ],
    "TPSE": [
        "https://www.serenahotels.com/about-us/governance",
    ],
    "SGL": [
        "https://www.standardmedia.co.ke/corporate/investors",
    ],
    "UNGA": [
        "https://ungagroup.com/investor-relations/",
    ],
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/pdf,*/*;q=0.8",
}

PDF_LINK_RE = re.compile(r'href=["\']([^"\']+\.pdf(?:\?[^"\']*)?)["\']', re.IGNORECASE)
ANNUAL_KEYWORDS = ("annual", "report", "financial", "audited", "integrated", "results", "statement", "2025", "2024", "2023", "2022", "2021", "2020", "2019")


def _http_get(url: str, timeout: int = 12) -> Tuple[int, bytes]:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return int(getattr(resp, "status", 200)), resp.read()


def _validate_pdf_bytes(data: bytes) -> int:
    """Return page count if valid readable PDF (>=5 pages), else 0."""
    if not data or not data[:8].startswith(b"%PDF-"):
        return 0
    try:
        import io
        from pypdf import PdfReader

        reader = PdfReader(io.BytesIO(data))
        return len(reader.pages)
    except Exception:
        return 0


def crawl_ticker_ir_pdfs(ticker: str, max_pdfs: int = 7) -> Dict[str, Any]:
    """
    Crawl official IR pages for `ticker`, download up to `max_pdfs` valid multi-page
    Annual Report PDFs into `data/pdf_reports/`, and index them immediately.
    """
    sym = ticker.strip().upper()
    pages = IR_REPORT_PAGES.get(sym, [])
    if not pages:
        return {"ticker": sym, "status": "no_ir_urls", "downloaded": [], "skipped": [], "errors": []}

    PDF_DIR.mkdir(parents=True, exist_ok=True)
    discovered_urls: List[str] = []
    errors: List[str] = []

    for page_url in pages:
        try:
            _, html_bytes = _http_get(page_url, timeout=10)
            html = html_bytes.decode("utf-8", errors="ignore")
            for m in PDF_LINK_RE.finditer(html):
                raw_href = m.group(1).strip()
                full_url = urllib.parse.urljoin(page_url, raw_href)
                low = full_url.lower()
                if any(kw in low for kw in ANNUAL_KEYWORDS) and full_url not in discovered_urls:
                    discovered_urls.append(full_url)
        except Exception as exc:
            errors.append(f"{page_url}: {exc}")

    # Prioritize recent years (2025 -> 2019)
    def _year_rank(u: str) -> int:
        for yr in range(2026, 2018, -1):
            if str(yr) in u:
                return -yr
        return 0

    discovered_urls.sort(key=_year_rank)

    indexer = get_pdf_indexer()
    downloaded: List[Dict[str, Any]] = []
    skipped: List[str] = []

    for pdf_url in discovered_urls[: max_pdfs * 2]:
        if len(downloaded) >= max_pdfs:
            break
        raw_name = Path(urllib.parse.urlparse(pdf_url).path).name
        clean_name = re.sub(r"[^A-Za-z0-9._\-]+", "_", raw_name)
        if not clean_name.lower().endswith(".pdf"):
            clean_name += ".pdf"
        if not clean_name.upper().startswith(f"{sym}_"):
            clean_name = f"{sym}_{clean_name}"
        dest = PDF_DIR / clean_name

        if dest.exists() and dest.stat().st_size > 50_000:
            idx_res = indexer.index_single_pdf(dest, ticker=sym)
            if idx_res.get("pages", 0) >= 5:
                skipped.append(clean_name)
                downloaded.append(idx_res)
                continue

        try:
            _, data = _http_get(pdf_url, timeout=20)
            page_cnt = _validate_pdf_bytes(data)
            if page_cnt < 5:
                errors.append(f"Skipped invalid/short PDF ({page_cnt}p): {pdf_url}")
                continue
            dest.write_bytes(data)
            idx_res = indexer.index_single_pdf(dest, ticker=sym, force=True)
            downloaded.append(idx_res)
            time.sleep(0.25)
        except Exception as exc:
            errors.append(f"Failed {pdf_url}: {exc}")

    return {
        "ticker": sym,
        "status": "ok" if downloaded else "blocked_or_js_ir_page",
        "discovered_count": len(discovered_urls),
        "downloaded": downloaded,
        "skipped": skipped,
        "errors": errors[:5],
    }


def cleanup_corrupt_pdfs() -> List[str]:
    """Remove any truncated/0-page corrupt PDFs from `data/pdf_reports/`."""
    removed: List[str] = []
    if not PDF_DIR.exists():
        return removed
    for pdf in PDF_DIR.glob("*.pdf"):
        if "7Yr_Audited_Annual_Report" in pdf.name:
            continue
        if _validate_pdf_bytes(pdf.read_bytes()) < 5:
            pdf.unlink(missing_ok=True)
            removed.append(pdf.name)
    return removed
