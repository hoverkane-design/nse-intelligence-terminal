#!/usr/bin/env python3
"""
Real Audited Annual Report PDF Note Indexer & Verbatim Page-Citation Engine
===========================================================================
Uses PyMuPDF (`pymupdf` / `fitz`) with `pypdf` fallback + SQLite FTS5 to:
  1. Index every page of every real Official Audited Annual Report PDF in `data/pdf_reports/`.
  2. Automatically detect Financial Statement Note headings (Note 1..50, Borrowings,
     Finance Costs, Expected Credit Losses, Key Audit Matters, Dividends, Related Parties).
  3. Return verbatim, page-numbered, clickable PDF citations (`/download/pdf/<file>#page=<N>`)
     whenever a financial analyst asks "Why did profit drop?" or "Who are the lenders?"
     or searches any keyword across a company's audited reports.
  4. Support instant on-the-fly upload & indexing of new NSE Audited Annual Report PDFs
     (e.g., KCB, Sasini, Safaricom, Equity, Co-op, etc.).
"""

from __future__ import annotations

import os
import re
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

BASE_DIR = Path(__file__).resolve().parent.parent
PDF_DIR = BASE_DIR / "data" / "pdf_reports"
INDEX_DB_PATH = PDF_DIR / "pdf_notes_index.db"

# Heuristic threshold: real official corporate annual reports are > 50 KB
OFFICIAL_PDF_MIN_BYTES = 50_000

# Common Financial Statement Note header patterns inside IFRS / NSE Annual Reports
NOTE_HEADER_RE = re.compile(
    r"(?:^|\n)\s*(?:Note\s+)?(\d{1,2})[\.\)]\s+([A-Z][A-Za-z0-9\s,&/\-\(\)]{3,70})",
    re.MULTILINE,
)

TOPIC_KEYWORDS: Dict[str, List[str]] = {
    "profit": [
        "finance costs", "profit before", "loss before", "operating expenses",
        "impairment", "fair value", "foreign exchange", "revenue", "biological assets",
    ],
    "debt": [
        "borrowings", "bank overdraft", "term loan", "lender", "interest rate",
        "medium term note", "corporate bond", "maturity", "covenant", "lease liabilities",
        "finance costs", "credit facilities",
    ],
    "dividend": [
        "dividend", "proposed dividend", "interim dividend", "final dividend", "retained earnings",
    ],
    "auditor": [
        "key audit matters", "independent auditor", "expected credit loss", "going concern",
        "contingent liabilities", "litigation",
    ],
    "governance": [
        "directors' remuneration", "key management", "related party", "shareholding", "emoluments",
    ],
}


def _extract_pages_text(pdf_path: Path) -> List[Tuple[int, str]]:
    """Extract (1-based page_number, clean_text) using PyMuPDF (fast) with pypdf fallback."""
    for mod_name in ("pymupdf", "fitz"):
        try:
            mod = __import__(mod_name)
            pages: List[Tuple[int, str]] = []
            with mod.open(str(pdf_path)) as doc:
                for i, page in enumerate(doc, start=1):
                    txt = page.get_text("text") or ""
                    pages.append((i, txt))
            if pages:
                return pages
        except Exception:
            pass

    try:
        from pypdf import PdfReader  # type: ignore

        reader = PdfReader(str(pdf_path))
        pages = []
        for i, page in enumerate(reader.pages, start=1):
            try:
                txt = page.extract_text() or ""
            except Exception:
                txt = ""
            pages.append((i, txt))
        if pages:
            return pages
    except Exception:
        pass

    return []


def _detect_note_heading(page_text: str) -> str:
    """Detect the primary Financial Statement Note heading on a page, if present."""
    for m in NOTE_HEADER_RE.finditer(page_text[:1400]):
        num = m.group(1)
        title = re.sub(r"\s+", " ", m.group(2)).strip(" .:-")
        # Filter out date/year false positives like "2024 ..." or pure numbers
        if len(title) >= 4 and not title[0].isdigit():
            return f"Note {num}: {title}"

    # Check major unnumbered report sections
    head = page_text[:600].lower()
    for label, kw in [
        ("Key Audit Matters", "key audit matter"),
        ("Independent Auditor's Report", "independent auditor"),
        ("Borrowings & Debt Facilities", "borrowings"),
        ("Finance Income & Costs", "finance costs"),
        ("Related Party Transactions", "related party"),
        ("Contingent Liabilities", "contingent liabilit"),
        ("Directors' Remuneration", "directors' remuneration"),
    ]:
        if kw in head:
            return label
    return ""


def _infer_ticker_from_filename(filename: str) -> str:
    stem = Path(filename).stem.upper()
    prefix = re.split(r"[_\-\s]+", stem)[0]
    return prefix if 2 <= len(prefix) <= 8 else "UNKNOWN"


class PDFNoteIndexer:
    """SQLite FTS5 full-text index over all audited NSE Annual Report PDFs on disk."""

    def __init__(self, pdf_dir: Path = PDF_DIR, db_path: Path = INDEX_DB_PATH) -> None:
        self.pdf_dir = Path(pdf_dir)
        self.db_path = Path(db_path)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path, timeout=30.0)
        conn.execute("PRAGMA journal_mode=WAL;")
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS indexed_pdfs (
                    filename TEXT PRIMARY KEY,
                    ticker TEXT NOT NULL,
                    source_type TEXT NOT NULL,
                    file_size INTEGER NOT NULL,
                    mtime REAL NOT NULL,
                    page_count INTEGER NOT NULL,
                    indexed_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS pdf_pages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    filename TEXT NOT NULL,
                    ticker TEXT NOT NULL,
                    source_type TEXT NOT NULL,
                    page_num INTEGER NOT NULL,
                    note_heading TEXT NOT NULL,
                    content TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_pdf_pages_ticker
                ON pdf_pages (ticker, source_type, page_num)
                """
            )
            conn.execute(
                """
                CREATE VIRTUAL TABLE IF NOT EXISTS pdf_pages_fts USING fts5(
                    ticker,
                    filename,
                    source_type,
                    note_heading,
                    content,
                    page_num UNINDEXED
                )
                """
            )
            conn.commit()

    def index_single_pdf(self, pdf_path: Path, ticker: Optional[str] = None, force: bool = False) -> Dict[str, Any]:
        """Index (or re-index if modified) a single PDF file into SQLite FTS5."""
        pdf_path = Path(pdf_path)
        if not pdf_path.exists():
            return {"status": "missing", "filename": pdf_path.name}

        stat = pdf_path.stat()
        fname = pdf_path.name
        sym = (ticker or _infer_ticker_from_filename(fname)).strip().upper()
        source_type = (
            "VERIFIED_OFFICIAL_PDF"
            if stat.st_size >= OFFICIAL_PDF_MIN_BYTES and "7Yr_Audited_Annual_Report" not in fname
            else "GENERATED_DOSSIER_PDF"
        )

        with self._connect() as conn:
            existing = conn.execute(
                "SELECT file_size, mtime, page_count FROM indexed_pdfs WHERE filename = ?",
                (fname,),
            ).fetchone()
            if (
                not force
                and existing is not None
                and int(existing[0]) == stat.st_size
                and abs(float(existing[1]) - stat.st_mtime) < 1.0
            ):
                return {
                    "status": "cached",
                    "filename": fname,
                    "ticker": sym,
                    "source_type": source_type,
                    "pages": int(existing[2]),
                }

        pages = _extract_pages_text(pdf_path)
        if len(pages) == 0:
            source_type = "UNREADABLE_PDF"
        elif stat.st_size >= OFFICIAL_PDF_MIN_BYTES and len(pages) >= 5 and "7Yr_Audited_Annual_Report" not in fname:
            source_type = "VERIFIED_OFFICIAL_PDF"
        else:
            source_type = "GENERATED_DOSSIER_PDF"
        now_iso = datetime.now().isoformat(timespec="seconds")

        with self._connect() as conn:
            conn.execute("DELETE FROM pdf_pages WHERE filename = ?", (fname,))
            conn.execute("DELETE FROM pdf_pages_fts WHERE filename = ?", (fname,))

            note_count = 0
            for page_num, text in pages:
                clean = re.sub(r"[ \t]+", " ", text).strip()
                if not clean:
                    continue
                heading = _detect_note_heading(clean)
                if heading:
                    note_count += 1
                conn.execute(
                    """
                    INSERT INTO pdf_pages (filename, ticker, source_type, page_num, note_heading, content)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (fname, sym, source_type, page_num, heading, clean),
                )
                conn.execute(
                    """
                    INSERT INTO pdf_pages_fts (ticker, filename, source_type, note_heading, content, page_num)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (sym, fname, source_type, heading, clean, page_num),
                )

            conn.execute(
                """
                INSERT INTO indexed_pdfs (filename, ticker, source_type, file_size, mtime, page_count, indexed_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(filename) DO UPDATE SET
                    ticker = excluded.ticker,
                    source_type = excluded.source_type,
                    file_size = excluded.file_size,
                    mtime = excluded.mtime,
                    page_count = excluded.page_count,
                    indexed_at = excluded.indexed_at
                """,
                (fname, sym, source_type, stat.st_size, stat.st_mtime, len(pages), now_iso),
            )
            conn.commit()

        return {
            "status": "indexed",
            "filename": fname,
            "ticker": sym,
            "source_type": source_type,
            "pages": len(pages),
            "detected_notes": note_count,
        }

    def sync_all_pdfs(self, official_only: bool = False) -> List[Dict[str, Any]]:
        """Scan `data/pdf_reports/` and ensure all PDFs are indexed."""
        if not self.pdf_dir.exists():
            return []
        results = []
        for pdf_file in sorted(self.pdf_dir.glob("*.pdf")):
            if official_only and pdf_file.stat().st_size < OFFICIAL_PDF_MIN_BYTES:
                continue
            results.append(self.index_single_pdf(pdf_file))
        return results

    def get_ticker_pdf_status(self, ticker: str) -> Dict[str, Any]:
        """Return indexed PDFs and detected note headings for `ticker`."""
        sym = ticker.strip().upper()
        with self._connect() as conn:
            files = conn.execute(
                """
                SELECT filename, source_type, file_size, page_count, indexed_at
                FROM indexed_pdfs
                WHERE ticker = ?
                ORDER BY CASE WHEN source_type = 'VERIFIED_OFFICIAL_PDF' THEN 0 ELSE 1 END, file_size DESC
                """,
                (sym,),
            ).fetchall()

            notes = conn.execute(
                """
                SELECT filename, source_type, page_num, note_heading
                FROM pdf_pages
                WHERE ticker = ? AND note_heading != ''
                ORDER BY CASE WHEN source_type = 'VERIFIED_OFFICIAL_PDF' THEN 0 ELSE 1 END, page_num ASC
                LIMIT 40
                """,
                (sym,),
            ).fetchall()

        has_official = any(f[1] == "VERIFIED_OFFICIAL_PDF" and int(f[3]) >= 5 for f in files)
        return {
            "ticker": sym,
            "has_official_pdf": has_official,
            "files": [
                {
                    "filename": f[0],
                    "source_type": f[1],
                    "size_kb": round(f[2] / 1024.0, 1),
                    "pages": int(f[3]),
                    "indexed_at": f[4],
                }
                for f in files
            ],
            "detected_notes": [
                {
                    "filename": n[0],
                    "source_type": n[1],
                    "page": int(n[2]),
                    "heading": n[3],
                    "url": f"/download/pdf/{n[0]}#page={n[2]}",
                }
                for n in notes
            ],
        }

    def search_citations(
        self,
        ticker: str,
        query: str,
        limit: int = 5,
    ) -> List[Dict[str, Any]]:
        """
        Full-text search across indexed PDFs for `ticker` and return verbatim
        quotes with exact page numbers and clickable `/download/pdf/<file>#page=<N>` URLs.
        Prioritizes `VERIFIED_OFFICIAL_PDF` over generated dossiers.
        """
        sym = ticker.strip().upper()
        raw_q = (query or "").strip()
        if not raw_q:
            return []

        # Build clean FTS5 OR-query from meaningful tokens + topic expansions
        q_low = raw_q.lower()
        terms: List[str] = []

        # Expand common financial analyst questions to exact IFRS footnote vocabulary
        if any(w in q_low for w in ["debt", "lender", "loan", "borrow", "interest", "bond", "bank"]):
            terms.extend(TOPIC_KEYWORDS["debt"])
        if any(w in q_low for w in ["profit", "drop", "loss", "margin", "earn", "why", "revenue"]):
            terms.extend(TOPIC_KEYWORDS["profit"])
        if any(w in q_low for w in ["dividend", "dps", "payout"]):
            terms.extend(TOPIC_KEYWORDS["dividend"])
        if any(w in q_low for w in ["audit", "kam", "risk", "litigation", "contingent"]):
            terms.extend(TOPIC_KEYWORDS["auditor"])
        if any(w in q_low for w in ["director", "ceo", "governance", "related", "shareholder"]):
            terms.extend(TOPIC_KEYWORDS["governance"])

        # Also add raw user keywords (>=3 chars, stripping punctuation & stop words)
        stop = {"why", "did", "the", "and", "how", "much", "who", "are", "for", "with", "what", "does", "they", "this", "that", "from", "have"}
        for tok in re.findall(r"[A-Za-z0-9]{3,}", raw_q):
            if tok.lower() not in stop:
                terms.append(tok)

        if not terms:
            terms = ["profit", "borrowings", "revenue"]

        # Deduplicate and build safe FTS5 match expression
        uniq_terms = list(dict.fromkeys(terms))[:14]
        fts_expr = " OR ".join(f'"{t}"' for t in uniq_terms)

        rows = []
        with self._connect() as conn:
            try:
                rows = conn.execute(
                    """
                    SELECT
                        filename,
                        source_type,
                        page_num,
                        note_heading,
                        snippet(pdf_pages_fts, 4, '[[', ']]', ' ... ', 34) AS excerpt,
                        bm25(pdf_pages_fts) AS rank
                    FROM pdf_pages_fts
                    WHERE ticker = ? AND pdf_pages_fts MATCH ?
                    ORDER BY CASE WHEN source_type = 'VERIFIED_OFFICIAL_PDF' THEN 0 ELSE 1 END, rank ASC
                    LIMIT ?
                    """,
                    (sym, fts_expr, limit),
                ).fetchall()
            except sqlite3.OperationalError:
                rows = []

        citations: List[Dict[str, Any]] = []
        for fname, src_type, page_num, heading, excerpt, _rank in rows:
            clean_quote = re.sub(r"\s+", " ", excerpt or "").strip()
            citations.append(
                {
                    "filename": fname,
                    "source_type": src_type,
                    "badge": (
                        f"VERIFIED AUDITED PDF • p. {page_num}"
                        if src_type == "VERIFIED_OFFICIAL_PDF"
                        else f"7-Yr Forensic Dossier • p. {page_num}"
                    ),
                    "page": int(page_num),
                    "note_heading": heading or f"Page {page_num}",
                    "quote": clean_quote,
                    "url": f"/download/pdf/{fname}#page={page_num}",
                }
            )
        return citations


# Module-level singleton
_INDEXER: Optional[PDFNoteIndexer] = None


def get_pdf_indexer() -> PDFNoteIndexer:
    global _INDEXER
    if _INDEXER is None:
        _INDEXER = PDFNoteIndexer()
        _INDEXER.sync_all_pdfs(official_only=False)
    return _INDEXER
