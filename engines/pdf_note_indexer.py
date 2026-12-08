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

import json
import os
import re
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

BASE_DIR = Path(__file__).resolve().parent.parent
PDF_DIR = BASE_DIR / "data" / "pdf_reports"
OCR_CACHE_DIR = PDF_DIR / "ocr_cache"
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
    "business_model": [
        "segment reporting", "operating segments", "principal activities", "business model",
        "revenue from contracts", "net interest income", "fee and commission", "geographical",
    ],
    "banking": [
        "net interest income", "interest income", "interest expense", "fee and commission",
        "loans and advances", "customer deposits", "non-performing", "capital adequacy",
        "cost to income", "government securities",
    ],
    "insurance": [
        "insurance revenue", "gross written premium", "insurance service result",
        "claims", "reinsurance", "solvency", "combined ratio",
    ],
    "governance": [
        "directors' remuneration", "key management", "related party", "shareholding",
        "major shareholders", "top ten", "emoluments",
    ],
    "cashflow": [
        "statement of cash flows", "operating activities", "cash generated from operations",
        "net cash from operating", "net cash flows from operating", "cash flows from operating",
    ],
    "npl": [
        "non-performing", "expected credit loss", "stage 3", "impairment losses on loans",
    ],
    "capex": [
        "purchase of property", "capital expenditure", "investing activities",
    ],
    "equity": [
        "total equity", "net asset value", "shareholders funds", "earnings per share",
    ],
}


def _load_ocr_cache(pdf_path: Path) -> Dict[int, str]:
    """Load per-page OCR text cache if present in `data/pdf_reports/ocr_cache/`."""
    cache_file = OCR_CACHE_DIR / f"{pdf_path.name}.ocr.json"
    if not cache_file.exists():
        return {}
    try:
        raw = json.loads(cache_file.read_text(encoding="utf-8"))
        return {int(k): str(v) for k, v in raw.items() if v}
    except Exception:
        return {}


def _extract_pages_text(pdf_path: Path) -> List[Tuple[int, str]]:
    """Extract (1-based page_number, clean_text) using PyMuPDF (fast) with pypdf fallback + OCR cache merge."""
    ocr_cache = _load_ocr_cache(pdf_path)

    for mod_name in ("pymupdf", "fitz"):
        try:
            mod = __import__(mod_name)
            pages: List[Tuple[int, str]] = []
            with mod.open(str(pdf_path)) as doc:
                for i, page in enumerate(doc, start=1):
                    txt = page.get_text("text") or ""
                    if len(txt.strip()) < 25 and i in ocr_cache:
                        txt = ocr_cache[i]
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
            if len(txt.strip()) < 25 and i in ocr_cache:
                txt = ocr_cache[i]
            pages.append((i, txt))
        if pages:
            return pages
    except Exception:
        pass

    return []


_AGM_BOILERPLATE_RE = re.compile(
    r"notice\s+of\s+(?:the\s+)?(?:\d+\w*\s+)?annual\s+general\s+meeting|form\s+of\s+proxy|instrument\s+appointing\s+a\s+proxy|"
    r"to\s+read\s+the\s+notice|to\s+receive\s+and\s+adopt|to\s+re-?elect|determine\s+if\s+a\s+quorum|table\s+of\s+contents",
    re.I,
)

_VALID_IFRS_NOTE_KW = (
    "revenue", "income", "interest", "fee", "commission", "cost of sales", "operating",
    "expense", "staff", "employee", "finance", "tax", "earnings per share", "dividend",
    "property", "plant", "equipment", "investment propert", "biological", "intangible",
    "goodwill", "lease", "right-of-use", "right of use", "loans", "advances", "deposits",
    "government securities", "treasury", "receivable", "inventor", "cash", "share capital",
    "reserve", "equity", "borrowing", "debt", "deferred tax", "provision", "contingent",
    "commitment", "litigation", "related part", "segment", "financial risk", "credit risk",
    "liquidity risk", "market risk", "capital", "subsequent", "subsidiar", "associate",
    "joint venture", "fair value", "impairment", "expected credit", "insurance", "claim",
    "reinsurance", "premium", "remuneration", "emolument", "accounting polic", "reporting entity",
    "basis of preparation", "going concern", "discontinued", "payables", "other assets",
    "other liabilities", "foreign exchange", "currency", "financial instruments", "retirement",
    "pension", "non-controlling", "revaluation", "depreciation", "amortisation",
)

_BAD_NOTE_TITLE_RE = re.compile(
    r"^(?:to\s+(?:read|receive|approve|elect|re-?elect|appoint|consider|note|transact|authorise|confirm)|"
    r"about\s+this\s+report|table\s+of\s+contents|contents|our\s+(?:vision|mission|purpose|journey|people|strategy)|"
    r"the\s+instrument|in\s+accordance\s+with|a\s+member\s+entitled|proxy|agenda|screen\s+sector)",
    re.I,
)


def _detect_note_heading(page_text: str) -> str:
    """Detect genuine Primary Financial Statements & IFRS Financial Statement Note headings (filtering out AGM/TOC/Policy noise)."""
    if not page_text:
        return ""
    head = page_text[:900].lower()

    # Reject AGM notices, proxy forms, and Table of Contents pages
    if _AGM_BOILERPLATE_RE.search(head):
        return ""

    is_notes_section = bool(
        re.search(
            r"notes?\s+to\s+the\s+(?:consolidated\s+|condensed\s+|summary\s+)?financial\s+statements|notes?\s*\(continued\)",
            page_text[:500],
            re.I,
        )
    )
    is_policy_page = bool(
        re.search(
            r"(?:material|significant|summary\s+of(?:\s+significant)?)\s+accounting\s+polic(?:y|ies)",
            head,
            re.I,
        )
    )

    # 1. Primary Financial Statements & Auditor Report (ONLY when NOT inside Notes/Accounting Policies,
    #    and matched as a standalone line header — never mid-sentence like "recognised in the statement of profit or loss")
    if re.search(r"(?:^|\n)\s*(?:independent\s+auditor['’]?s?\s+report|report\s+of\s+the\s+independent\s+auditor|key\s+audit\s+matters?)", head):
        return "Independent Auditor's Report / KAMs"

    if not is_notes_section and not is_policy_page:
        for label, pat in [
            ("Statement of Cash Flows", r"(?:^|\n)\s*(?:consolidated\s+|group\s+|company\s+|condensed\s+|summary\s+)*statement[s]?\s+of\s+cash\s*flows?"),
            ("Statement of Profit or Loss", r"(?:^|\n)\s*(?:consolidated\s+|group\s+|company\s+|condensed\s+|summary\s+)*(?:statement[s]?\s+of\s+profit\s+or\s+loss|income\s+statement|statement[s]?\s+of\s+comprehensive\s+income)"),
            ("Statement of Financial Position", r"(?:^|\n)\s*(?:consolidated\s+|group\s+|company\s+|condensed\s+|summary\s+)*(?:statement[s]?\s+of\s+financial\s+position|balance\s+sheet)"),
            ("Statement of Changes in Equity", r"(?:^|\n)\s*(?:consolidated\s+|group\s+|company\s+|condensed\s+|summary\s+)*statement[s]?\s+of\s+changes\s+in\s+equity"),
        ]:
            if re.search(pat, head):
                return label

    # 2. Numbered IFRS Financial Statement Notes (strictly validated against real note context & vocabulary)
    is_notes_page = is_notes_section or bool(
        re.search(r"kshs['’]?\s*000|shs['’]?\s*000|kshs\s*million|shs\s*million", page_text[:1500], re.I)
    )
    for m in NOTE_HEADER_RE.finditer(page_text[:1600]):
        num = int(m.group(1))
        if num < 1 or num > 65:
            continue
        title = re.sub(r"\s+", " ", m.group(2)).strip(" .:-")
        if len(title) < 4 or title[0].isdigit():
            continue
        if _BAD_NOTE_TITLE_RE.search(title):
            continue
        t_low = title.lower()
        has_ifrs_kw = any(kw in t_low for kw in _VALID_IFRS_NOTE_KW)
        if has_ifrs_kw and (is_notes_page or num <= 55):
            return f"Note {num}: {title[:68]}"

    if is_policy_page:
        return "Note 2: Material Accounting Policies"

    # 3. Named Governance / Ownership / Remuneration sections (only on dedicated section headers)
    for label, pat in [
        ("Directors' Remuneration Report", r"directors['’]?\s+remuneration\s+report"),
        ("Shareholding Structure / Top 10", r"(?:shareholding\s+structure|top\s+(?:ten|10)\s+shareholders|major\s+shareholders)"),
        ("Related Party Transactions", r"(?:^|\n)\s*(?:\d+[\.\)]\s+)?related\s+part(?:y|ies)\s+(?:transactions|disclosures|balances)"),
        ("Contingent Liabilities & Commitments", r"(?:^|\n)\s*(?:\d+[\.\)]\s+)?contingent\s+liabilities"),
        ("Segment Reporting", r"(?:^|\n)\s*(?:\d+[\.\)]\s+)?(?:operating\s+)?segment(?:s|\s+reporting|\s+information)"),
    ]:
        if re.search(pat, head):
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
        elif stat.st_size >= OFFICIAL_PDF_MIN_BYTES and len(pages) >= 1 and "7Yr_Audited_Annual_Report" not in fname:
            source_type = "VERIFIED_OFFICIAL_PDF"
        else:
            source_type = "GENERATED_DOSSIER_PDF"
        now_iso = datetime.now().isoformat(timespec="seconds")

        with self._connect() as conn:
            conn.execute("DELETE FROM pdf_pages WHERE filename = ?", (fname,))
            conn.execute("DELETE FROM pdf_pages_fts WHERE filename = ?", (fname,))

            note_count = 0
            text_pages = 0
            for page_num, text in pages:
                clean = re.sub(r"[ \t]+", " ", text).strip()
                if not clean:
                    continue
                text_pages += 1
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
            "text_pages": text_pages,
            "detected_notes": note_count,
        }

    def sync_all_pdfs(self, official_only: bool = False) -> List[Dict[str, Any]]:
        """Scan `data/pdf_reports/` and ensure all PDFs are indexed (and prune deleted files)."""
        if not self.pdf_dir.exists():
            return []
        on_disk_files = sorted(self.pdf_dir.glob("*.pdf"))
        on_disk_names = {p.name for p in on_disk_files}

        # Prune stale index entries for PDFs removed from disk
        if not official_only:
            with self._connect() as conn:
                indexed_names = [
                    r[0] for r in conn.execute("SELECT filename FROM indexed_pdfs").fetchall()
                ]
                stale = [fn for fn in indexed_names if fn not in on_disk_names]
                for fn in stale:
                    conn.execute("DELETE FROM indexed_pdfs WHERE filename = ?", (fn,))
                    conn.execute("DELETE FROM pdf_pages WHERE filename = ?", (fn,))
                    conn.execute("DELETE FROM pdf_pages_fts WHERE filename = ?", (fn,))
                if stale:
                    conn.commit()

        results = []
        for pdf_file in on_disk_files:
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
                ORDER BY CASE WHEN source_type = 'VERIFIED_OFFICIAL_PDF' THEN 0 ELSE 1 END, filename DESC
                """,
                (sym,),
            ).fetchall()

            notes = conn.execute(
                """
                SELECT filename, source_type, page_num, note_heading
                FROM pdf_pages
                WHERE ticker = ? AND note_heading != ''
                ORDER BY CASE WHEN source_type = 'VERIFIED_OFFICIAL_PDF' THEN 0 ELSE 1 END, filename DESC, page_num ASC
                LIMIT 50
                """,
                (sym,),
            ).fetchall()

        has_official = any(f[1] == "VERIFIED_OFFICIAL_PDF" and int(f[3]) >= 1 for f in files)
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

        # Build clean FTS5 OR-query from meaningful tokens + IFRS acronym/topic expansions
        q_low = raw_q.lower()
        terms: List[str] = []

        # Expand common financial analyst questions & acronyms to exact IFRS footnote vocabulary
        topic_heading_hints: List[str] = []
        if re.search(r"\b(ocf|fcf|cash\s*flow|cashflow|operating\s*cash|cash\s*generated)\b", q_low):
            terms.extend(TOPIC_KEYWORDS["cashflow"])
            topic_heading_hints.extend(["cash flow", "operating activities"])
        if re.search(r"\b(business\s*model|segment|how\s+does.*make\s+money|economic\s+engine|principal\s+activit)\b", q_low):
            terms.extend(TOPIC_KEYWORDS["business_model"])
            topic_heading_hints.extend(["segment", "revenue", "interest income", "operating"])
        if re.search(r"\b(nii|nim|nfi|net\s*interest|deposit|casa|loan\s*book|cost[\-\s]to[\-\s]income|cost\s*of\s*risk|capital\s*adequacy)\b", q_low):
            terms.extend(TOPIC_KEYWORDS["banking"])
            topic_heading_hints.extend(["interest", "loans", "deposits", "capital", "profit or loss"])
        if re.search(r"\b(gwp|premium|combined\s*ratio|underwriting|solvency|claims|reinsurance)\b", q_low):
            terms.extend(TOPIC_KEYWORDS["insurance"])
            topic_heading_hints.extend(["insurance", "claims", "premium", "solvency"])
        if any(w in q_low for w in ["debt", "lender", "loan", "borrow", "interest", "bond", "overdraft", "facility", "covenant"]):
            terms.extend(TOPIC_KEYWORDS["debt"])
            topic_heading_hints.extend(["borrowing", "finance cost", "loan", "lease"])
        if re.search(r"\b(pat|pbt|ebitda|eps|turnover|sales|net\s*profit|net\s*income|operating\s*income)\b", q_low) or any(w in q_low for w in ["profit", "drop", "loss", "margin", "earn", "why", "revenue"]):
            terms.extend(TOPIC_KEYWORDS["profit"])
            topic_heading_hints.extend(["profit or loss", "revenue", "interest income", "finance"])
        if re.search(r"\b(dps|div)\b", q_low) or any(w in q_low for w in ["dividend", "payout", "yield"]):
            terms.extend(TOPIC_KEYWORDS["dividend"])
            topic_heading_hints.extend(["dividend", "equity"])
        if re.search(r"\b(npl|npls|bad\s*loan|stage\s*3|ecl|impairment)\b", q_low):
            terms.extend(TOPIC_KEYWORDS["npl"])
            topic_heading_hints.extend(["credit", "impairment", "loans", "receivable"])
        if re.search(r"\b(capex|capital\s*expenditure)\b", q_low):
            terms.extend(TOPIC_KEYWORDS["capex"])
            topic_heading_hints.extend(["property", "cash flow"])
        if re.search(r"\b(nav|book\s*value|total\s*equity|roe)\b", q_low):
            terms.extend(TOPIC_KEYWORDS["equity"])
            topic_heading_hints.extend(["financial position", "equity", "investment propert"])
        if any(w in q_low for w in ["audit", "kam", "risk", "litigation", "contingent", "going concern", "red flag", "forensic", "shenanigan"]):
            terms.extend(TOPIC_KEYWORDS["auditor"])
            topic_heading_hints.extend(["auditor", "contingent", "risk", "related part"])
        if any(w in q_low for w in ["director", "ceo", "chair", "governance", "related", "shareholder", "remuneration", "fee", "owner"]):
            terms.extend(TOPIC_KEYWORDS["governance"])
            topic_heading_hints.extend(["remuneration", "sharehold", "related part", "director"])

        # Check if user explicitly asked for a specific year (e.g. "2024" or "FY24")
        req_years = set(re.findall(r"\b(201[6-9]|202[0-6])\b", raw_q))
        for m_fy in re.finditer(r"\bfy\s*['\-]?(1[6-9]|2[0-6])\b", q_low):
            req_years.add(f"20{m_fy.group(1)}")

        # Add raw user keywords (>=3 chars, stripping stop words, shorthand acronyms already expanded, and bare years)
        stop = {
            "why", "did", "the", "and", "how", "much", "who", "are", "for", "with", "what",
            "was", "were", "does", "they", "this", "that", "from", "have", "has", "show",
            "give", "tell", "about", "their", "its", "ocf", "pat", "pbt", "eps", "dps", "npl", "nav", "fcf",
        }
        for tok in re.findall(r"[A-Za-z0-9]{3,}", raw_q):
            tl = tok.lower()
            if tl not in stop and tok not in req_years:
                terms.append(tok)

        if not terms:
            terms = ["profit", "borrowings", "revenue"]

        # Deduplicate and build safe FTS5 match expression
        uniq_terms = list(dict.fromkeys(terms))[:14]
        fts_expr = " OR ".join(f'"{t}"' for t in uniq_terms)

        fetch_k = max(limit * 14, 70)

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
                    (sym, fts_expr, fetch_k),
                ).fetchall()
            except sqlite3.OperationalError:
                rows = []

        # Re-rank candidates: VERIFIED_OFFICIAL_PDF first, strongly boost matching IFRS headings, penalize AGM/TOC noise
        want_agm = any(w in q_low for w in ("agm", "proxy", "resolution", "notice"))

        def _score_row(r: Tuple[Any, ...]) -> Tuple[int, float]:
            fname, src_type, _page_num, heading, excerpt, bm25_rank = r
            is_dossier = 0 if src_type == "VERIFIED_OFFICIAL_PDF" else 1
            yr_m = re.search(r"(201[6-9]|202[0-6])", fname)
            yr = int(yr_m.group(1)) if yr_m else 2015
            yr_str = str(yr)

            score = float(bm25_rank or 0.0)
            h_low = (heading or "").lower()
            e_low = (excerpt or "").lower()

            # Penalize AGM notice / proxy / table-of-contents pages unless explicitly asked
            if not want_agm and _AGM_BOILERPLATE_RE.search(e_low):
                score += 12.0

            # Strong bonus when the detected note heading directly matches the topic!
            if h_low:
                score -= 0.6
                if topic_heading_hints and any(ht in h_low for ht in topic_heading_hints):
                    score -= 4.5

            if req_years:
                if yr_str in req_years:
                    score -= 10.0
                elif str(yr - 1) in req_years:
                    score -= 4.0
            else:
                score -= (yr - 2015) * 0.55
            return (is_dossier, score)

        ranked_rows = sorted(rows, key=_score_row)

        # Keep top results, capping duplicates from the same page
        seen_pages = set()
        selected_rows = []
        for r in ranked_rows:
            key = (r[0], int(r[2]))
            if key in seen_pages:
                continue
            seen_pages.add(key)
            selected_rows.append(r)
            if len(selected_rows) >= limit:
                break

        citations: List[Dict[str, Any]] = []
        for fname, src_type, page_num, heading, excerpt, _rank in selected_rows:
            clean_quote = re.sub(r"\s+", " ", excerpt or "").strip()
            yr_m = re.search(r"(201[6-9]|202[0-6])", fname)
            yr_tag = f" ({yr_m.group(1)})" if yr_m else ""
            citations.append(
                {
                    "filename": fname,
                    "source_type": src_type,
                    "badge": (
                        f"VERIFIED AUDITED PDF{yr_tag} • p. {page_num}"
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
