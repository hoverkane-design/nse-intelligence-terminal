# Kenya NSE Equity Intelligence & Buy-Side Financial Analyst Terminal

> **An institutional-style Fundamental, Forensic & Technical Intelligence Workbench for Nairobi Securities Exchange (NSE) equities** — built to answer the exact questions a buy-side equity analyst asks on a single company: *"Why did profit drop?"*, *"Who are the lenders and how much debt?"*, *"What is the live news?"*, and *"Does the 5-timeframe technical chart agree?"*

![Python](https://img.shields.io/badge/Python-3.11%2B-3776ab?logo=python&logoColor=white)
![Framework](https://img.shields.io/badge/Web%20Terminal-Flask%20%2B%20Plotly-000000)
![Coverage](https://img.shields.io/badge/Coverage-33%20NSE%20Dossiers-10b981)

---

## Core Modules

### 0. Buy-Side Financial Analyst Workbench (`engines/analyst_workbench.py`)
- **Interactive "Ask the Financial Analyst" Q&A**: Ask natural-language questions on any covered NSE counter (e.g., `SASN` Sasini, `SCOM`, `EABL`, `KPLC`, `COOP`, `CTUM`, `DTK`, `EQTY`, `KCB`) — *"Why did profit drop?"*, *"Who are the lenders & how much debt?"*, *"Is the dividend safe?"*, *"Latest news & catalysts?"*, or *"Buy or Sell confluence?"*.
- **Causal Profit Attribution Waterfall**: Decomposes YoY Net Profit changes into Top-Line Revenue effects, Operating Margin / Cost compression, Finance & Interest Expense spikes, FX / Fair-Value swings, and Operating Cash Flow conversion quality (`OCF / PAT`).
- **Debt & Lender X-Ray**: Breaks down individual lenders (Stanbic, NCBA, Absa, KCB, IFC, EIB, JICA, AfDB, Exim Bank, Corporate Bond/MTN holders), principal amounts, currency mix, floating vs. fixed interest rates, maturity walls, Interest Coverage Ratio (`EBIT / Interest`), plus a **live Borrowings Note Paste Extractor** for any NSE Annual Report PDF.
- **Group Corporate Structure & Subsidiary Profit Tree (`engines/subsidiary_tree.py`)**: Interactive Plotly hierarchical org-chart & clickable profit-share table breaking down holding-company subsidiaries across East Africa (e.g., KCB Group → KCB Kenya, TMB DRC, BPR Rwanda, KCB Tanzania, Uganda, South Sudan, Burundi, NBK; Equity → EquityBCDC DRC, Uganda, Rwanda, Tanzania; Safaricom → Kenya & Ethiopia; EABL → KBL, UBL, Serengeti TZ; Sasini → Tea, Coffee, Macadamia/Avocado). Ask *"KCB Tanzania how much money did the sub make?"* directly in the Analyst Q&A.
- **Real Audited Annual Report PDF Note Citation Engine & 7-Yr Crawler (`engines/pdf_note_indexer.py`, `engines/official_pdf_crawler.py`)**: Uses PyMuPDF / `pypdf` + SQLite FTS5 to index every page & Financial Statement Note (`Note 1..50`) of real NSE Audited Annual Report PDFs (`data/pdf_reports/`) — returning **verbatim quotes with exact clickable page links (`/download/pdf/<file>#page=<N>`)**, verified source badges, a 1-click **Auto-Fetch 7-Yr Official PDFs** crawler, and 1-click upload for JS/403-protected IR portals.
- **Sector Peer Valuation & Technical Comps**: Compares the active company side-by-side against all NSE peers in its sector on Spot Price, Trailing P/E (vs. sector median), Dividend Yield, 2-Yr PAT Growth, NPL % / Interest Coverage, Fundamental Alpha, and 5-TF Technical Signal.
- **Live Company-Specific News Wire**: Pulls real-time Kenyan business & NSE RSS headlines filtered specifically for the active company with automatic sentiment tagging (`BULLISH` / `BEARISH` / `NEUTRAL`).

### 1. Live Technical Bridge (`engines/technical_bridge.py`)
- Connects directly to [`nse-charting-app`](https://github.com/hoverkane-design/nse-charting-app)'s local SQLite cache (`nse_data.db`) to display live TradingView `NSEKE` closes, Daily `RSI(14)`, 5-timeframe Top-Down Market Structure states (`1W`, `1D`, `4H`, `2H`, `1H`), strict `|score| > 5.0` `BUY`/`SELL` badges, and a **1-click "Open Live Technical Chart"** launcher.

### 2. Company DNA, 7-Year Audited Vault & Governance Forensics
- **7-Year Audited Financials (2019–2025)** exported to CSV and multi-page institutional PDFs (`data/audited_7yr/`, `data/pdf_reports/`).
- **Director & Shareholder "Family Tree" Link-Analysis Graph** mapping Tier-1 Controlling Shareholders → Board of Directors → Company Hub → Auditors & Supply-Chain Partners.
- **4-Section Annual Report Forensic Analyzer**: CEO/Chairman Promise vs. Delivery, Director Emoluments vs. PAT growth, Auditor Key Audit Matters (KAMs), and Note Cross-Relations.
- **KMD Weather-to-Agri/Hydro Engine & EPRA Supply-Chain Knock-On Simulator**.

---

## Quickstart

```powershell
git clone https://github.com/hoverkane-design/nse-intelligence-terminal.git
cd nse-intelligence-terminal
pip install -r requirements.txt
python app.py
```

Then open **`http://127.0.0.1:5055`** in your browser.
