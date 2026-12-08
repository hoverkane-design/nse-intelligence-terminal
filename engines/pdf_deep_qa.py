#!/usr/bin/env python3
"""
Institutional Deep PDF Evidence & Table-Line Extractor (`pdf_deep_qa.py`)
=========================================================================
Aligned directly with:
  - The Kenyan Equity Fundamental Analysis Handbook
  - The NSE Sector Fundamental Analysis Checklist (all 11 NSE sectors)

Instead of returning generic textbook bullets, this engine:
  1. Maps any specific sector or forensic analyst question (e.g., Banking CASA/Core Capital/
     Stage 1-3 NPLs/Liquidity Gap; Insurance Combined Ratio/Solvency/Reinsurance;
     Agriculture Biological Assets/Hectares/Yield; Energy MW Capacity/System Losses/PPAs;
     Telecoms M-PESA/ARPU/Capex; Hospitality Occupancy/ADR/RevPAR; Holding Co NAV/SOTP;
     Universal OCF/Debt Schedule/Receivables Ageing/Related Parties/Litigation/NCI)
     to exact IFRS disclosure phrases.
  2. Searches `pdf_pages_fts` with strict AND-phrase queries first (excluding AGM/TOC noise),
     prioritizing requested year or newest official audited PDFs (2024-2026).
  3. Reads the FULL text of the best matching audited PDF pages, detects reporting units
     (`KShs '000`, `KShs Million`, `USD`, `%`) and reporting period, and extracts the EXACT
     verbatim numerical lines & disclosures directly from the audited statements/notes.
  4. Returns an Analyst Evidence Log (`Source -> Page/Note -> Units -> Disclosed Lines`)
     with honest reporting whenever a specific sub-metric is not disclosed in the PDFs.
"""

from __future__ import annotations

import re
import sqlite3
from typing import Any, Dict, List, Optional, Tuple

from engines.pdf_note_indexer import INDEX_DB_PATH, _AGM_BOILERPLATE_RE

# ==============================================================================
# 1. COMPLETE 11-SECTOR + UNIVERSAL ANALYST CONCEPT REGISTRY
# ==============================================================================
# Each entry:
#   id, title, sectors (None = universal), trigger_re,
#   strict_queries (FTS5 AND queries tried first),
#   broad_terms (fallback OR terms + line-scoring keywords),
#   heading_hints (preferred IFRS headings),
#   analyst_check (1-line institutional Handbook interpretation / follow-up check)
CONCEPT_REGISTRY: List[Dict[str, Any]] = [
    # --- BANKING (Checklist Section 1) ---
    {
        "id": "bank_capital_adequacy",
        "title": "Capital Adequacy, Core Capital & Risk-Weighted Assets (CBK)",
        "sectors": {"Banking"},
        "trigger_re": r"\b(capital\s*adequacy|core\s*capital|total\s*capital|tier\s*1|tier\s*2|rwa|risk[\-\s]weighted|cbk\s*minimum|capital\s*buffer|statutory\s*capital)\b",
        "strict_queries": [
            '"core capital" AND "risk weighted"',
            '"core capital" AND "total capital"',
            '"capital adequacy" AND ("core" OR "statutory")',
        ],
        "broad_terms": ["core capital", "total capital", "risk weighted assets", "capital adequacy", "statutory minimum", "tier 1", "tier 2"],
        "heading_hints": ["capital", "financial risk", "note"],
        "analyst_check": "Handbook Banking Check: Compare Core Capital/TRWA (CBK min 10.5%) and Total Capital/TRWA (CBK min 14.5%) buffers to assess dividend capacity and RWA growth headroom.",
    },
    {
        "id": "bank_npl_staging",
        "title": "Asset Quality: Stage 1 / 2 / 3 NPL Migration, ECL & Coverage",
        "sectors": {"Banking"},
        "trigger_re": r"\b(stage\s*[123]|npl|non[\-\s]performing|bad\s*loan|ecl|expected\s*credit|impairment|loss\s*allowance|credit\s*loss|cost\s*of\s*risk|write[\-\s]?off|restructur|coverage\s*ratio)\b",
        "strict_queries": [
            '"stage 1" AND "stage 2" AND "stage 3" AND ("12-month" OR "lifetime" OR "gross" OR "allowance")',
            '"stage 1" AND "stage 3" AND ("loans" OR "allowance" OR "gross")',
            '"non-performing" AND ("loans" OR "impairment" OR "provision")',
            '"expected credit loss" AND "loans and advances"',
        ],
        "broad_terms": ["stage 1", "stage 2", "stage 3", "non-performing", "loss allowance", "impairment", "write-off", "restructured", "credit risk", "cost of risk"],
        "heading_hints": ["loans", "credit risk", "impairment", "financial risk"],
        "analyst_check": "Handbook Banking Check: Track Stage 2 -> Stage 3 migration, write-offs, restructured loans, and NPL coverage separately to verify whether provisions are adequate for the cycle.",
    },
    {
        "id": "bank_loan_mix",
        "title": "Gross Loan Book Breakdown by Product, Sector & Collateral",
        "sectors": {"Banking"},
        "trigger_re": r"\b(loan\s*book|gross\s*loans|loans\s*and\s*advances|loan\s*mix|corporate\s*loans|sme\s*loans|mortgages?|consumer\s*loans|sector\s*concentration|collateral)\b",
        "strict_queries": [
            '"loans and advances to customers" AND ("corporate" OR "retail" OR "mortgage" OR "overdraft")',
            '"loans and advances" AND ("manufacturing" OR "real estate" OR "agriculture" OR "trade")',
        ],
        "broad_terms": ["loans and advances", "overdrafts", "term loans", "mortgages", "corporate", "retail", "sme", "real estate", "manufacturing", "collateral"],
        "heading_hints": ["loans", "credit risk", "segment"],
        "analyst_check": "Handbook Banking Check: Inspect sector concentration (real estate, construction, trade, government contractors) and collateral enforceability.",
    },
    {
        "id": "bank_deposit_casa",
        "title": "Funding Architecture: Customer Deposits, CASA Mix & Cost of Deposits",
        "sectors": {"Banking"},
        "trigger_re": r"\b(casa|deposit\s*mix|customer\s*deposits|current\s*accounts?|savings\s*accounts?|term\s*deposits?|cost\s*of\s*deposits|cost\s*of\s*funds|funding\s*mix|wholesale\s*funding)\b",
        "strict_queries": [
            '"customer deposits" AND ("savings" OR "current" OR "demand" OR "term")',
            '"deposits from customers" AND ("savings" OR "current" OR "demand" OR "fixed")',
            '"customer deposits" AND "fixed"',
        ],
        "broad_terms": ["customer deposits", "deposits from customers", "current and demand", "savings accounts", "savings deposits", "term deposits", "fixed deposits", "call deposits", "cost of deposits"],
        "heading_hints": ["customer deposits", "deposits from customers"],
        "analyst_check": "Handbook Banking Check: Higher CASA (current + savings) lowers funding cost; watch reliance on expensive term/institutional deposits.",
    },
    {
        "id": "bank_nii_nim_repricing",
        "title": "Net Interest Income (NII), NIM, Government Securities & Rate Repricing",
        "sectors": {"Banking"},
        "trigger_re": r"\b(nii|nim|net\s*interest|interest\s*income|interest\s*expense|government\s*securities|treasury\s*bills?|treasury\s*bonds?|repricing|interest[\-\s]rate\s*sensitivity|yield\s*on\s*loans|nfi|non[\-\s]funded|non[\-\s]interest|fee\s*and\s*commission|fx\s*trading)\b",
        "strict_queries": [
            '"interest income" AND "government securities" AND "loans and advances"',
            '"net interest income" AND ("fee and commission" OR "non-interest" OR "operating income")',
            '"interest rate risk" AND ("months" OR "sensitivity" OR "basis points")',
        ],
        "broad_terms": ["net interest income", "interest income", "interest expense", "government securities", "treasury bonds", "fee and commission", "foreign exchange", "net interest margin", "basis points"],
        "heading_hints": ["interest", "fee", "profit or loss", "market risk", "government securities"],
        "analyst_check": "Handbook Banking Check: Separate recurring NII & transaction fees from one-off FX/bond trading gains, and check sovereign T-bond share of earning assets.",
    },
    {
        "id": "bank_efficiency_cir",
        "title": "Operating Efficiency: Cost-to-Income Ratio (CIR) & Expense Breakdown",
        "sectors": {"Banking"},
        "trigger_re": r"\b(cost[\-\s]to[\-\s]income|cir|operating\s*expenses?|staff\s*costs?|efficiency|branch|digital\s*spend|administration\s*expenses?)\b",
        "strict_queries": [
            '"cost to income" OR ("staff costs" AND "operating expenses")',
            '"employee benefits" AND "operating expenses"',
        ],
        "broad_terms": ["cost to income", "staff costs", "employee benefits", "operating expenses", "depreciation", "premises", "technology", "administrative"],
        "heading_hints": ["operating", "staff", "employee", "profit or loss"],
        "analyst_check": "Handbook Banking Check: Split staff, premises, and tech spend against Total Operating Income (NII + NFI) to test genuine operating leverage.",
    },
    {
        "id": "bank_liquidity_gap",
        "title": "Liquidity Ratio, Liquid Assets & Contractual Maturity Gap",
        "sectors": {"Banking"},
        "trigger_re": r"\b(liquidity\s*ratio|liquidity\s*gap|liquidity\s*risk|maturity\s*profile|liquid\s*assets|cbk\s*balances|interbank|encumber|pledged\s*securities)\b",
        "strict_queries": [
            '"liquidity risk" AND ("up to 1 month" OR "1-3 months" OR "maturity")',
            '"liquidity ratio" AND ("statutory" OR "minimum" OR "20%")',
        ],
        "broad_terms": ["liquidity ratio", "liquidity risk", "maturity", "up to 1 month", "cash and balances", "central bank", "interbank", "liquid assets"],
        "heading_hints": ["liquidity", "financial risk", "cash"],
        "analyst_check": "Handbook Banking Check: Compare statutory liquidity ratio (CBK min 20%) and inspect short-term contractual maturity gaps & unpledged securities.",
    },
    {
        "id": "bank_off_balance",
        "title": "Off-Balance-Sheet Risks: Guarantees, Letters of Credit & Commitments",
        "sectors": {"Banking"},
        "trigger_re": r"\b(off[\-\s]balance|guarantees?|letters?\s*of\s*credit|performance\s*bonds?|undrawn|acceptances|derivatives?|commitments)\b",
        "strict_queries": [
            '"letters of credit" AND "guarantees"',
            '"contingent liabilities" AND ("guarantees" OR "commitments")',
        ],
        "broad_terms": ["letters of credit", "guarantees", "performance bonds", "undrawn", "commitments", "acceptances", "contingent liabilities", "derivatives"],
        "heading_hints": ["contingent", "commitments", "off-balance"],
        "analyst_check": "Handbook Banking Check: Off-balance-sheet guarantees & undrawn lines can crystallize into credit losses during a downturn.",
    },

    # --- INSURANCE (Checklist Section 2) ---
    {
        "id": "ins_underwriting",
        "title": "Insurance Underwriting: GWP, Insurance Revenue, Claims & Combined Ratio",
        "sectors": {"Insurance"},
        "trigger_re": r"\b(gwp|gross\s*written|insurance\s*revenue|insurance\s*service|combined\s*ratio|loss\s*ratio|expense\s*ratio|underwriting|claims|ibnr|reserve|persistency|lapse|reinsurance)\b",
        "strict_queries": [
            '"insurance revenue" AND "insurance service"',
            '"gross written premium" OR ("claims" AND "reinsurance")',
            '"combined ratio" OR "loss ratio" OR "claims incurred"',
        ],
        "broad_terms": ["insurance revenue", "insurance service", "gross written premium", "claims", "reinsurance", "combined ratio", "loss ratio", "expense ratio", "ibnr", "contractual service margin"],
        "heading_hints": ["insurance", "profit or loss", "claims", "reinsurance", "segment"],
        "analyst_check": "Handbook Insurance Check: Separate underwriting profit (Combined Ratio < 100%) from investment float income, and check prior-year reserve releases.",
    },
    {
        "id": "ins_solvency_float",
        "title": "Insurance Solvency Margin (IRA) & Investment Float Portfolio",
        "sectors": {"Insurance"},
        "trigger_re": r"\b(solvency|ira|capital\s*adequacy|investment\s*portfolio|investment\s*income|float|government\s*securities|asset[\-\s]liability|duration)\b",
        "strict_queries": [
            '"solvency" AND ("capital" OR "ratio" OR "ira" OR "required")',
            '"investment income" AND ("government securities" OR "equities" OR "deposits")',
        ],
        "broad_terms": ["solvency", "capital adequacy", "required capital", "available capital", "investment income", "government securities", "fixed deposits", "investment properties"],
        "heading_hints": ["capital", "solvency", "investment", "financial risk"],
        "analyst_check": "Handbook Insurance Check: Verify IRA solvency headroom above 100% and check credit quality, liquidity, and duration matching of the investment portfolio.",
    },

    # --- AGRICULTURE (Checklist Section 3) ---
    {
        "id": "agri_biological",
        "title": "IAS 41 Biological Assets: Fair-Value Gains vs Cash Earnings",
        "sectors": {"Agriculture"},
        "trigger_re": r"\b(biological|ias\s*41|bearer\s*plant|fair\s*value|timber|fuelwood|tea\s*bush|livestock|forestry|replanting)\b",
        "strict_queries": [
            '"biological assets" AND ("fair value" OR "gains" OR "assumptions")',
            '"biological assets" AND ("tea" OR "timber" OR "avocado" OR "coffee" OR "macadamia")',
        ],
        "broad_terms": ["biological assets", "fair value", "bearer plants", "timber", "tea", "avocado", "macadamia", "coffee", "discount rate", "harvest"],
        "heading_hints": ["biological", "fair value", "profit or loss"],
        "analyst_check": "Handbook Agriculture Check: Strip non-cash IAS 41 biological fair-value gains from headline profit to see true cash operating earnings.",
    },
    {
        "id": "agri_yield_land",
        "title": "Plantation Operations: Acreage, Yield, Harvest Output, FX & Land",
        "sectors": {"Agriculture"},
        "trigger_re": r"\b(hectare|acreage|yield|harvest|crop|kilogram|kg|tonne|rainfall|weather|drought|auction|mombasa|export|land|title|lease|avocado|macadamia|tea|coffee)\b",
        "strict_queries": [
            '("hectares" OR "acreage" OR "kilogram" OR "tonnes") AND ("tea" OR "coffee" OR "avocado" OR "macadamia" OR "crop")',
            '"mombasa" OR "auction" OR "export sales" OR "rainfall"',
        ],
        "broad_terms": ["hectares", "acreage", "yield", "kilograms", "tonnes", "harvest", "rainfall", "auction", "export", "freehold", "leasehold", "land", "tea", "avocado", "macadamia", "coffee"],
        "heading_hints": ["property", "biological", "segment", "revenue", "lease"],
        "analyst_check": "Handbook Agriculture Check: Cross-check harvest volumes, cost per kg, realised USD/EUR price, and land lease tenure/encumbrances.",
    },

    # --- ENERGY & PETROLEUM (Checklist Section 6) ---
    {
        "id": "energy_generation_utility",
        "title": "Power Generation & Utility KPIs: Capacity (MW), Mix, Tariffs & System Losses",
        "sectors": {"Energy & Petroleum"},
        "trigger_re": r"\b(capacity|mw|megawatt|geothermal|hydro|wind|thermal|dispatch|ppa|power\s*purchase|tariff|system\s*loss(?:es)?|collection\s*efficiency|kplc|kengen|epra|throughput|pipeline|fuel\s*volume|lubricant|station)\b",
        "strict_queries": [
            '("geothermal" OR "hydro") AND ("mw" OR "capacity" OR "gwh" OR "generation")',
            '"system losses" AND ("%" OR "gwh" OR "transmission" OR "distribution")',
            '"power purchase" OR "transmission" OR "tariff"',
            '("lubricants" OR "service stations" OR "throughput" OR "fuel") AND ("revenue" OR "volume" OR "litres")',
        ],
        "broad_terms": ["installed capacity", "geothermal", "hydro", "gwh", "mw", "system losses", "power purchase", "tariff", "kplc", "epra", "lubricants", "service stations", "pipeline", "throughput", "fuel"],
        "heading_hints": ["segment", "revenue", "property", "receivable"],
        "analyst_check": "Handbook Energy Check: Check dependable vs installed capacity, hydrology/geothermal mix, system losses, GoK/utility receivable ageing, and FX debt mismatch.",
    },

    # --- TELECOMS (Checklist Section 7) ---
    {
        "id": "telecom_kpis",
        "title": "Telecom & Fintech KPIs: M-PESA, ARPU, Subscribers, Capex & Ethiopia",
        "sectors": {"Telecommunications"},
        "trigger_re": r"\b(m[\-\s]?pesa|arpu|subscriber|churn|data\s*revenue|voice|fibre|fiber|ethiopia|birr|ias\s*29|spectrum|tower|take\s*rate|fuliza|ziidi)\b",
        "strict_queries": [
            '"m-pesa" AND ("revenue" OR "customers" OR "active" OR "transactions")',
            '"arpu" OR ("subscribers" AND "data") OR ("ethiopia" AND "hyperinflation")',
        ],
        "broad_terms": ["m-pesa", "arpu", "active customers", "subscribers", "churn", "mobile data", "fibre", "capex", "ethiopia", "birr", "ias 29", "spectrum"],
        "heading_hints": ["segment", "revenue", "intangible", "lease"],
        "analyst_check": "Handbook Telecom Check: Verify active (not just registered) subscribers, M-PESA take rate, capex intensity, and FCF after IFRS 16 tower leases.",
    },

    # --- HOSPITALITY / MEDIA / EXCHANGE (Checklist Sections 8 & 11) ---
    {
        "id": "hospitality_kpis",
        "title": "Hospitality Unit Economics: Occupancy, ADR, RevPAR & Properties",
        "sectors": {"Commercial & Services"},
        "trigger_re": r"\b(occupancy|adr|revpar|room\s*night|hotel|lodge|safari|tourism|bed\s*night|f&b|refurbishment)\b",
        "strict_queries": [
            '"occupancy" AND ("room" OR "hotel" OR "lodge" OR "revenue")',
            '"revpar" OR "average daily rate" OR "room nights"',
        ],
        "broad_terms": ["occupancy", "adr", "revpar", "room", "lodges", "hotels", "safari", "tourism", "tanzania", "uganda", "refurbishment"],
        "heading_hints": ["segment", "revenue", "property", "borrowing"],
        "analyst_check": "Handbook Hospitality Check: Track Occupancy, ADR, RevPAR, USD revenue share vs USD debt, and refurbishment maintenance capex.",
    },
    {
        "id": "media_exchange_kpis",
        "title": "Media / Exchange Operating Drivers: Digital vs Print, Ad Yield & Turnover",
        "sectors": {"Commercial & Services", "Investment Services"},
        "trigger_re": r"\b(print|circulation|advertising|ad\s*revenue|digital\s*subscription|paywall|newsprint|broadcast|equity\s*turnover|listing\s*fees?|transaction\s*fees?|trading\s*volume)\b",
        "strict_queries": [
            '("advertising" OR "circulation" OR "digital") AND ("revenue" OR "print" OR "broadcast")',
            '("equity turnover" OR "listing fees" OR "transaction levy") AND ("revenue" OR "income")',
        ],
        "broad_terms": ["advertising", "circulation", "print", "digital", "broadcast", "newsprint", "equity turnover", "listing fees", "transaction", "data fees"],
        "heading_hints": ["segment", "revenue", "receivable"],
        "analyst_check": "Handbook Commercial Check: Separate secularly declining legacy lines from recurring digital/data fees and inspect government ad receivable ECLs.",
    },

    # --- INVESTMENT / HOLDING COMPANIES (Checklist Section 10) ---
    {
        "id": "holding_nav_sotp",
        "title": "Holding Company Look-Through NAV, Material Holdings & Two Rivers/Real Estate",
        "sectors": {"Investment", "Construction & Allied", "Automobiles & Accessories"},
        "trigger_re": r"\b(nav|net\s*asset\s*value|two\s*rivers|vipingo|sotp|sum[\-\s]of[\-\s]the[\-\s]parts|investment\s*propert|land\s*bank|holding\s*company|portfolio\s*valuation|associates?|cummins|watu)\b",
        "strict_queries": [
            '"net asset value" OR ("investment properties" AND "fair value")',
            '"two rivers" OR "vipingo" OR ("investment in associates" AND "share of profit")',
        ],
        "broad_terms": ["net asset value", "investment properties", "fair value gain", "two rivers", "vipingo", "associates", "subsidiaries", "real estate", "athi river", "watu", "cummins"],
        "heading_hints": ["investment propert", "associate", "subsidiar", "financial position"],
        "analyst_check": "Handbook Holding/Property Check: Separate realised cash dividends & land-sale proceeds from non-cash fair-value gains; inspect parent vs subsidiary debt.",
    },

    # --- MANUFACTURING / CONSTRUCTION / AUTO WORKING CAPITAL & UNIT ECONOMICS ---
    {
        "id": "mfg_inventory_receivables",
        "title": "Working Capital Forensics: Inventory, Trade Receivables Ageing & Gross Margin",
        "sectors": None,
        "trigger_re": r"\b(inventory|inventories|stock\s*days|dio|dso|dpo|working\s*capital|receivables?|ageing|aging|trade\s*payables?|gross\s*margin|cost\s*of\s*sales|raw\s*material|wheat|clinker|resin|capacity|utilisation|utilization|utilisation)\b",
        "strict_queries": [
            '"inventories" AND ("raw materials" OR "finished goods" OR "provision" OR "obsolescence")',
            '"trade and other receivables" AND ("impairment" OR "expected credit" OR "past due" OR "days")',
            '"cost of sales" AND ("raw materials" OR "gross profit" OR "energy")',
        ],
        "broad_terms": ["inventories", "raw materials", "finished goods", "trade receivables", "past due", "expected credit loss", "cost of sales", "gross profit", "trade payables", "capacity", "utilisation"],
        "heading_hints": ["inventor", "receivable", "cost of sales", "profit or loss", "credit risk"],
        "analyst_check": "Handbook Working-Capital Check: Compare receivables & inventory growth against sales growth and check ageing/impairment provisions.",
    },

    # --- UNIVERSAL ACCOUNTING, CASH FLOW, DEBT, GOVERNANCE & LEGAL ---
    {
        "id": "universal_capex_fcf",
        "title": "Capex, Maintenance vs Expansion Spend & Free Cash Flow (FCF)",
        "sectors": None,
        "trigger_re": r"\b(capex|capital\s*expenditure|free\s*cash\s*flow|fcf|additions\s*to\s*property|maintenance\s*capex|purchase\s*of\s*property|investing\s*activities)\b",
        "strict_queries": [
            '"purchase of property" AND ("cash flows" OR "investing activities")',
            '"capital expenditure" OR ("additions" AND "property, plant and equipment")',
        ],
        "broad_terms": ["purchase of property", "investing activities", "capital expenditure", "additions", "property, plant and equipment", "free cash flow", "depreciation"],
        "heading_hints": ["cash flow", "property"],
        "analyst_check": "Handbook FCF Check: Simple FCF = OCF minus Capex (purchase of PPE & intangibles). Verify whether core OCF covers maintenance capex AND dividends.",
    },
    {
        "id": "universal_debt_schedule",
        "title": "Debt & Liquidity Schedule: Lenders, Currency, Rates, Maturity & Leases",
        "sectors": None,
        "trigger_re": r"\b(borrowings?|lenders?|debt\s*schedule|loan\s*facilit|maturity|covenant|refinanc|overdraft|medium[\-\s]term\s*note|corporate\s*bond|lease\s*liabilit|ifrs\s*16|finance\s*costs?|interest\s*cover|net\s*debt)\b",
        "strict_queries": [
            '"borrowings" AND ("interest rate" OR "maturity" OR "bank" OR "secured" OR "covenant")',
            '"lease liabilities" AND ("maturity" OR "interest")',
            '"finance costs" AND ("interest on" OR "foreign exchange" OR "borrowings")',
        ],
        "broad_terms": ["borrowings", "bank loan", "overdraft", "term loan", "interest rate", "maturity", "covenant", "security", "lease liabilities", "finance costs", "medium term note"],
        "heading_hints": ["borrowing", "finance", "lease", "liquidity"],
        "analyst_check": "Handbook Debt Check: Record lender, currency (KES vs USD), fixed/floating rate, maturity wall (12-24m), security pledged, and covenant headroom.",
    },
    {
        "id": "universal_related_party",
        "title": "Related-Party Transactions, Balances, Guarantees & Management Fees",
        "sectors": None,
        "trigger_re": r"\b(related\s*part|intercompany|management\s*fee|connected\s*lending|arm.?s\s*length|due\s*from\s*related|due\s*to\s*related|key\s*management)\b",
        "strict_queries": [
            '"related party" AND ("transactions" OR "balances" OR "key management" OR "directors")',
            '"related parties" AND ("sales" OR "loans" OR "due from" OR "due to")',
        ],
        "broad_terms": ["related party", "related parties", "key management", "due from related", "due to related", "management fees", "directors"],
        "heading_hints": ["related part", "remuneration"],
        "analyst_check": "Handbook Governance Check: Inspect whether related-party loans, management fees, or asset transfers are arm's length and material to minority shareholders.",
    },
    {
        "id": "universal_litigation_tax_nci",
        "title": "Litigation, Tax Disputes, Deferred Tax, NCI & Subsequent Events",
        "sectors": None,
        "trigger_re": r"\b(litigation|lawsuit|legal\s*claim|tax\s*dispute|kra|contingent|deferred\s*tax|effective\s*tax|nci|non[\-\s]controlling|minority\s*interest|subsequent\s*event|events?\s*after|going\s*concern|restatement|prior[\-\s]period)\b",
        "strict_queries": [
            '"contingent liabilities" AND ("legal" OR "tax" OR "litigation" OR "claims")',
            '"non-controlling interest" AND ("profit" OR "equity")',
            '"events after the reporting" OR "subsequent events" OR "going concern"',
        ],
        "broad_terms": ["contingent liabilities", "litigation", "legal", "kra", "tax assessment", "deferred tax", "non-controlling", "subsequent events", "events after", "going concern", "restated"],
        "heading_hints": ["contingent", "tax", "subsequent", "auditor", "equity"],
        "analyst_check": "Handbook Forensic Check: Separate parent-attributable profit from NCI, quantify KRA/legal contingencies, and read Events After Reporting Period.",
    },
    {
        "id": "universal_governance_owners",
        "title": "Shareholding Structure (Top 10), Directors' Shareholding & Remuneration",
        "sectors": None,
        "trigger_re": r"\b(top\s*(?:10|ten)\s*shareholders?|major\s*shareholders?|shareholding\s*structure|directors['’]?\s*(?:shareholding|remuneration|emoluments|pay|fees)|ceo\s*pay|executive\s*remuneration|free\s*float)\b",
        "strict_queries": [
            '("top 10" OR "top ten" OR "major shareholders") AND ("shares" OR "%")',
            '"directors" AND ("remuneration" OR "emoluments" OR "sitting allowance")',
        ],
        "broad_terms": ["major shareholders", "top 10", "top ten", "shareholding", "remuneration", "emoluments", "sitting allowance", "executive", "non-executive", "shares held"],
        "heading_hints": ["shareholding", "remuneration", "directors"],
        "analyst_check": "Handbook Governance Check: Cross-check controlling shareholder stakes, director share ownership, and whether executive/board pay grew faster than PAT.",
    },
]

# Dynamic Sector-Specific Quick-Ask Chips for Tab 0 UI
SECTOR_QUICK_QUESTIONS: Dict[str, List[Tuple[str, str]]] = {
    "Banking": [
        ("Business Model (NII/NFI)", "What is the business model and NII vs NFI mix?"),
        ("Capital Adequacy & RWA", "What is the core capital, total capital adequacy ratio and RWA vs CBK minimums?"),
        ("Stage 1/2/3 NPLs & ECL", "Show Stage 1, Stage 2 and Stage 3 NPL loans, impairment and coverage"),
        ("Deposit Mix & CASA", "What is the customer deposits mix and CASA share?"),
        ("Loans vs Govt Bonds", "Break down interest income from loans vs government securities"),
        ("Cost-to-Income & Staff", "What is the cost-to-income ratio and operating expenses?"),
        ("Off-Balance Guarantees", "What are the off-balance-sheet guarantees and letters of credit?"),
        ("Liquidity Gap", "What is the liquidity ratio and contractual maturity gap?"),
        ("Red Flags & Audit KAMs", "What are the red flags, earnings quality and auditor KAMs?"),
        ("2024 OCF", "What is 2024 OCF?"),
    ],
    "Insurance": [
        ("Business Model", "What is the business model across life, general and investment float?"),
        ("Underwriting & Combined Ratio", "What is insurance revenue, GWP, claims and combined ratio?"),
        ("IRA Solvency & Float", "What is the IRA solvency margin and investment portfolio?"),
        ("Reinsurance", "What is the reinsurance ceded and recoverables exposure?"),
        ("Red Flags & Audit KAMs", "What are the red flags, reserve releases and auditor KAMs?"),
        ("2024 OCF", "What is 2024 OCF?"),
    ],
    "Agriculture": [
        ("Business Model", "What is the business model, crop mix and export engine?"),
        ("Biological Assets (IAS 41)", "How much profit came from biological assets fair value gains?"),
        ("Acreage, Yield & Output", "What is the planted acreage, harvest volume and yield?"),
        ("Land & Leases", "What are the land titles, leases and biological assumptions?"),
        ("2024 OCF vs PAT", "What is 2024 OCF?"),
        ("Red Flags & Bear Case", "What are the red flags and bear case risks?"),
    ],
    "Manufacturing & Allied": [
        ("Business Model & Brands", "What is the business model, product mix and pricing power?"),
        ("Inventory & Cost of Sales", "What is inventory, raw materials, cost of sales and gross margin?"),
        ("Receivables & Working Cap", "What is trade receivables ageing, ECL and working capital?"),
        ("Capex & Free Cash Flow", "What is capital expenditure and free cash flow?"),
        ("Debt, Lenders & FX", "Who are the lenders, interest rates and borrowings maturity?"),
        ("Tax, Litigation & Related Parties", "Check contingent liabilities, KRA tax disputes and related parties"),
        ("2024 OCF", "What is 2024 OCF?"),
    ],
    "Construction & Allied": [
        ("Business Model & Plant", "What is the business model, plant capacity and regional footprint?"),
        ("Inventory & Receivables", "What is inventory, trade receivables ageing and gross margin?"),
        ("Investment Properties / Land", "What are investment properties, land fair value gains and NAV?"),
        ("Debt & Going Concern", "Who are the lenders, borrowings and going concern disclosures?"),
        ("Capex & FCF", "What is capital expenditure and free cash flow?"),
        ("2024 OCF", "What is 2024 OCF?"),
    ],
    "Energy & Petroleum": [
        ("Business Model", "What is the business model and tariff / margin framework?"),
        ("Capacity / Volumes & Mix", "What is installed capacity, generation mix or fuel volumes?"),
        ("System Losses & Receivables", "What are system losses and government / trade receivables?"),
        ("Debt & FX Exposure", "Who are the lenders, FX debt currency and maturity schedule?"),
        ("Capex & FCF", "What is capital expenditure and free cash flow?"),
        ("2024 OCF", "What is 2024 OCF?"),
    ],
    "Telecommunications": [
        ("Business Model", "What is the business model across connectivity and M-PESA?"),
        ("M-PESA & Fintech", "What are M-PESA active users, revenue and transaction metrics?"),
        ("ARPU, Subs & Ethiopia", "What is ARPU, subscribers, data revenue and Ethiopia IAS 29 impact?"),
        ("Capex, Leases & FCF", "What is capex, tower lease liabilities and free cash flow?"),
        ("Debt & Lenders", "Who are the lenders and how much debt do they owe?"),
        ("2024 OCF", "What is 2024 OCF?"),
    ],
    "Investment": [
        ("Business Model", "What is the holding company business model and material investments?"),
        ("NAV, Two Rivers & SOTP", "What is net asset value (NAV), Two Rivers and investment properties?"),
        ("Parent vs Sub Debt", "Who are the lenders, parent debt and finance costs?"),
        ("Governance & Owners", "Who are the top 10 shareholders, directors remuneration and related parties?"),
        ("Red Flags & Valuation", "What are the red flags and how should I value this holding company?"),
        ("2024 OCF", "What is 2024 OCF?"),
    ],
    "Investment Services": [
        ("Business Model", "What is the exchange business model across equity, bond and data fees?"),
        ("Turnover & Listing Fees", "What are equity turnover, transaction levy and listing fees?"),
        ("Cash, Float & Dividends", "What is cash, operating cash flow and dividend payout?"),
        ("Governance & Top 10", "Who are the top 10 shareholders and directors remuneration?"),
        ("2024 OCF", "What is 2024 OCF?"),
    ],
    "Commercial & Services": [
        ("Business Model", "What is the business model and segment revenue mix?"),
        ("Occupancy / Ad / Turnover KPIs", "What are the key operating KPIs (occupancy, ADR, advertising or turnover)?"),
        ("Receivables & Working Capital", "What is trade receivables ageing, ECL and working capital?"),
        ("Debt & Going Concern", "Who are the lenders, borrowings and going concern disclosures?"),
        ("Litigation & Contingent Liab", "Check contingent liabilities, litigation and going concern"),
        ("2024 OCF", "What is 2024 OCF?"),
    ],
    "Automobiles & Accessories": [
        ("Business Model", "What is the business model, franchise brands and associate stakes?"),
        ("Associates & Property NAV", "What are investment properties and share of profit of associates (Cummins/Watu)?"),
        ("Inventory & FX", "What is inventory ageing, working capital and FX exposure?"),
        ("Debt & Lenders", "Who are the lenders, trade finance and borrowings maturity?"),
        ("2024 OCF", "What is 2024 OCF?"),
        ("Red Flags & Valuation", "What are the red flags and valuation framework?"),
    ],
    "DEFAULT": [
        ("Business Model", "What is the business model and segment breakdown?"),
        ("Inventory & Receivables", "What is inventory, trade receivables ageing and gross margin?"),
        ("Capex & FCF", "What is capital expenditure and free cash flow?"),
        ("Debt & Lenders", "Who are the lenders, interest rates and borrowings maturity?"),
        ("Related Parties & Litigation", "Check related party transactions, contingent liabilities and litigation"),
        ("Red Flags & Audit KAMs", "What are the red flags, earnings quality and auditor KAMs?"),
        ("Governance & Top 10 Owners", "Who are the top 10 shareholders, board directors and remuneration?"),
        ("2024 OCF", "What is 2024 OCF?"),
    ],
}


def get_sector_quick_questions(sector: str) -> List[Dict[str, str]]:
    items = SECTOR_QUICK_QUESTIONS.get(sector) or SECTOR_QUICK_QUESTIONS["DEFAULT"]
    return [{"label": lbl, "question": q} for lbl, q in items]


def match_deep_concept(question: str, sector: str) -> Optional[Dict[str, Any]]:
    q_low = (question or "").strip().lower()
    if not q_low:
        return None
    # 1. Prefer concepts specifically scoped to this company's sector first
    for c in CONCEPT_REGISTRY:
        if c["sectors"] is not None and sector in c["sectors"]:
            if re.search(c["trigger_re"], q_low):
                return c
    # 2. Then check universal concepts (sectors is None) — NEVER cross-apply e.g. Agriculture IAS 41 to Cement/Banks!
    for c in CONCEPT_REGISTRY:
        if c["sectors"] is None:
            if re.search(c["trigger_re"], q_low):
                return c
    return None


def _detect_units_and_period(page_text: str) -> str:
    head = page_text[:1400]
    unit = ""
    for pat, lbl in [
        (r"(?:kshs?|shs?|kes)['’]?\s*000\b|\bin\s+thousands\b", "KES '000"),
        (r"(?:kshs?|shs?|kes)\s*million|\bin\s+millions\b", "KES Millions"),
        (r"(?:kshs?|shs?|kes)\s*billion|\bin\s+billions\b", "KES Billions"),
        (r"us\$['’]?\s*000|usd['’]?\s*000", "USD '000"),
        (r"rwf['’]?\s*000|frw['’]?\s*000", "RWF '000"),
    ]:
        if re.search(pat, head, re.I):
            unit = lbl
            break
    yrs = sorted(set(re.findall(r"\b(201[8-9]|202[0-6])\b", head)), reverse=True)[:3]
    parts = []
    if unit:
        parts.append(f"Units: {unit}")
    if yrs:
        parts.append(f"Cols/Periods: {' / '.join(yrs)}")
    return " • ".join(parts)


_NUM_CELL_RE = re.compile(r"^[\(\-\+]?(?:kshs?|shs?|kes|usd|us\$|eur)?\s*[\d,]+(?:\.\d+)?%?\)?$|^[\-\u2013\u2014]+$", re.I)
_POLICY_BOILERPLATE_RE = re.compile(
    r"(?:material|significant|summary\s+of(?:\s+significant)?)\s+accounting\s+polic(?:y|ies)|"
    r"new\s+and\s+amended\s+standards|standards\s+issued\s+but\s+not\s+yet\s+effective",
    re.I,
)


def _is_numeric_cell(s: str) -> bool:
    st = s.strip()
    if not st or len(st) > 42:
        return False
    # Single numeric cell or 2-5 space-separated numeric columns on one line
    tokens = st.split()
    if 1 <= len(tokens) <= 6 and all(_NUM_CELL_RE.match(t) for t in tokens):
        # Must contain at least one actual digit (not just dashes)
        return any(ch.isdigit() for ch in st)
    return False


def _extract_relevant_lines(page_text: str, keywords: List[str], max_lines: int = 7) -> List[str]:
    """
    Extract the highest-signal verbatim lines AND vertically-paired table values.
    PyMuPDF often extracts Kenyan IFRS tables with row labels on line N and numeric
    columns on lines N+1..N+4 — this pairs them back into `"Label -> val1 | val2 | val3"`.
    """
    raw_lines = [re.sub(r"\s+", " ", l).strip() for l in page_text.splitlines() if l.strip()]
    if len(raw_lines) < 5:
        raw_lines = [s.strip() for s in re.split(r"(?<=[.;])\s+|\s{3,}", page_text) if len(s.strip()) > 12]

    kw_low = [k.lower() for k in keywords if len(k) >= 2]
    scored: List[Tuple[float, int, str]] = []

    for idx, line in enumerate(raw_lines):
        if len(line) < 6 or len(line) > 260:
            continue
        low = line.lower()
        # Skip repetitive page headers / boilerplate footers / bare numeric cells
        if re.match(r"^(?:page\s+\d+|\d+\s+annual\s+report|annual\s+report\s+and\s+financial\s+statements)", low):
            continue
        if _AGM_BOILERPLATE_RE.search(low):
            continue
        if _is_numeric_cell(line):
            continue

        kw_hits = sum(1 for k in kw_low if k in low)
        if kw_hits == 0:
            continue

        nums = re.findall(r"(?:\(?[\d,]{2,}(?:\.\d+)?\)?|\d+(?:\.\d+)?%)", line)
        real_nums = [n for n in nums if not re.fullmatch(r"20[12]\d", n)]

        # Vertical table continuation pairing: if label line has 0 real numbers, look ahead 1..4 lines
        display_line = line
        attached_vals: List[str] = []
        if not real_nums:
            for step in range(1, 5):
                if idx + step >= len(raw_lines):
                    break
                nxt = raw_lines[idx + step]
                if _is_numeric_cell(nxt):
                    # Skip bare year headers like "2024" / "2023" unless paired with values
                    if re.fullmatch(r"20[12]\d", nxt.strip()):
                        continue
                    attached_vals.append(nxt.strip())
                else:
                    # Stop as soon as we hit another text row
                    break
            if attached_vals:
                display_line = f"{line}  ->  {'  |  '.join(attached_vals[:4])}"
                real_nums = attached_vals

        score = kw_hits * 4.0 + min(len(real_nums), 4) * 2.8
        if "%" in display_line:
            score += 1.8
        if any(u in low for u in ("ksh", "shs", "kes", "million", "billion", "total", "ratio", "net ", "gross ", "stage ", "core ", "solvency")):
            score += 1.5
        # Slight penalty for long narrative sentences with 0 numbers
        if not real_nums and len(line) > 130:
            score -= 2.5
        scored.append((score, idx, display_line))

    scored.sort(key=lambda x: (-x[0], x[1]))
    chosen: List[Tuple[int, str]] = []
    seen_txt = set()
    for _sc, idx, line in scored:
        key = line.lower()[:55]
        if key in seen_txt:
            continue
        seen_txt.add(key)
        chosen.append((idx, line))
        if len(chosen) >= max_lines:
            break
    chosen.sort(key=lambda x: x[0])
    return [line for _i, line in chosen]


def run_deep_pdf_qa(
    ticker: str,
    question: str,
    company: Dict[str, Any],
    concept: Optional[Dict[str, Any]] = None,
    limit_pages: int = 4,
) -> Dict[str, Any]:
    """
    Search `pdf_pages_fts` directly for full audited PDF pages matching `concept` or free-text `question`,
    extract exact verbatim numerical rows with units/periods, and return an Analyst Evidence Log.
    """
    sym = ticker.strip().upper()
    q_low = (question or "").strip().lower()
    req_years = set(re.findall(r"\b(201[6-9]|202[0-6])\b", question or ""))
    for m_fy in re.finditer(r"\bfy\s*['\-]?(1[6-9]|2[0-6])\b", q_low):
        req_years.add(f"20{m_fy.group(1)}")

    # Build candidate FTS5 queries (strict AND queries first, then broad OR fallback)
    fts_candidates: List[str] = []
    line_keywords: List[str] = []
    heading_hints: List[str] = []

    if concept is not None:
        raw_strict = list(concept.get("strict_queries") or [])
        q_words = [w for w in re.findall(r"[a-z0-9\-]{4,}", q_low)]
        matched_strict = [e for e in raw_strict if any(w in e.lower() for w in q_words)]
        other_strict = [e for e in raw_strict if e not in matched_strict]
        fts_candidates.extend(matched_strict + other_strict)
        strict_count = len(matched_strict) if matched_strict else len(raw_strict)
        line_keywords.extend(concept.get("broad_terms") or [])
        heading_hints.extend(concept.get("heading_hints") or [])
    else:
        strict_count = 0

    # Add meaningful user tokens as extra keywords & fallback query
    stop = {
        "what", "where", "when", "which", "does", "have", "from", "with", "this", "that",
        "show", "give", "tell", "about", "their", "company", "stock", "share", "please",
        "check", "find", "list", "break", "down", "much", "many", "into", "over", "under",
        "against", "between", "should", "could", "would", "there", "these", "those",
    }
    user_tokens = [
        t for t in re.findall(r"[A-Za-z][A-Za-z0-9\-]{2,}", question or "")
        if t.lower() not in stop and t not in req_years and t.upper() != sym
    ]
    line_keywords.extend(user_tokens)

    if len(user_tokens) >= 2:
        fts_candidates.append(" AND ".join(f'"{t}"' for t in user_tokens[:4]))
    or_pool = list(dict.fromkeys((concept.get("broad_terms") if concept else []) + user_tokens))[:10]
    if or_pool:
        fts_candidates.append(" OR ".join(f'"{t}"' for t in or_pool))

    conn = sqlite3.connect(str(INDEX_DB_PATH), timeout=20.0)
    raw_rows: List[Tuple[Any, ...]] = []
    seen_fp = set()
    try:
        for idx_q, expr in enumerate(fts_candidates):
            try:
                hits = conn.execute(
                    """
                    SELECT filename, source_type, page_num, note_heading, content, bm25(pdf_pages_fts) AS rank
                    FROM pdf_pages_fts
                    WHERE ticker = ? AND source_type = 'VERIFIED_OFFICIAL_PDF' AND pdf_pages_fts MATCH ?
                    ORDER BY rank ASC
                    LIMIT 100
                    """,
                    (sym, expr),
                ).fetchall()
            except sqlite3.OperationalError:
                hits = []
            for h in hits:
                key = (h[0], int(h[2]))
                if key not in seen_fp:
                    seen_fp.add(key)
                    raw_rows.append(h)
            # Let all strict_queries contribute so newest-year pages are always in the candidate pool;
            # only stop early once we have entered fallback queries and already found plenty of strong hits.
            if idx_q >= max(0, strict_count - 1) and len(raw_rows) >= 20:
                break
    finally:
        conn.close()

    # Score pages: penalize AGM/TOC/Note 2 Accounting Policy boilerplate, reward requested/newest year + matching IFRS heading + numeric density
    want_agm = any(w in q_low for w in ("agm", "proxy", "resolution"))
    want_policy = any(w in q_low for w in ("accounting policy", "accounting policies", "basis of preparation", "recognition policy", "methodology"))

    def _rank_page(r: Tuple[Any, ...]) -> float:
        fname, _src, _pno, heading, content, bm25_rank = r
        sc = float(bm25_rank or 0.0)
        head_low = (heading or "").lower()
        body_head = (content or "")[:900].lower()

        if not want_agm and _AGM_BOILERPLATE_RE.search(body_head):
            sc += 18.0
        # Strongly penalize Note 2 Material/Significant Accounting Policies unless user explicitly asks for policies
        if not want_policy and (
            "accounting polic" in head_low
            or _POLICY_BOILERPLATE_RE.search(body_head)
        ):
            sc += 9.5

        if head_low:
            sc -= 0.8
            if heading_hints and any(hh in head_low for hh in heading_hints):
                sc -= 5.5

        # Reward pages with dense quantitative tables (comma-separated numbers or percentages)
        num_cnt = len(re.findall(r"\b\d{1,3}(?:,\d{3})+\b|\d+(?:\.\d+)?%", (content or "")[:3500]))
        sc -= min(num_cnt, 20) * 0.35
        if num_cnt == 0 and not want_policy:
            sc += 4.0

        yr_m = re.search(r"(201[6-9]|202[0-6])", fname)
        yr = int(yr_m.group(1)) if yr_m else 2015
        if req_years:
            if str(yr) in req_years:
                sc -= 14.0
            elif str(yr - 1) in req_years:
                sc -= 6.0
        else:
            # Strongly favor newest audited reports (2024-2026) over older 2019-2021 archives
            sc -= (yr - 2015) * 2.4
        return sc

    raw_rows.sort(key=_rank_page)
    top_pages = raw_rows[:limit_pages]

    extracted_blocks: List[Dict[str, Any]] = []
    citations: List[Dict[str, Any]] = []
    bullets: List[str] = []

    for fname, src_type, page_num, heading, content, _rk in top_pages:
        yr_m = re.search(r"(201[6-9]|202[0-6])", fname)
        yr_tag = f" ({yr_m.group(1)})" if yr_m else ""
        units_meta = _detect_units_and_period(content or "")
        lines = _extract_relevant_lines(content or "", line_keywords, max_lines=6)
        clean_heading = heading or f"Page {page_num}"

        extracted_blocks.append({
            "filename": fname,
            "page": int(page_num),
            "heading": clean_heading,
            "units_meta": units_meta,
            "lines": lines,
            "url": f"/download/pdf/{fname}#page={page_num}",
        })

        preview_quote = " | ".join(lines[:3]) if lines else re.sub(r"\s+", " ", (content or "")[:240]).strip()
        citations.append({
            "filename": fname,
            "source_type": src_type,
            "badge": f"VERIFIED AUDITED PDF{yr_tag} • p. {page_num}",
            "page": int(page_num),
            "note_heading": clean_heading,
            "quote": preview_quote[:320],
            "url": f"/download/pdf/{fname}#page={page_num}",
        })

        if lines and len(bullets) < 10:
            hdr_tag = f"[{fname} • p. {page_num} • {clean_heading}" + (f" • {units_meta}" if units_meta else "") + "]"
            bullets.append(hdr_tag)
            for ln in lines[:4]:
                bullets.append(f"  ↳ {ln}")

    title = (
        f"{sym} ({company.get('name', sym)}) — {concept['title']}"
        if concept
        else f"{sym} ({company.get('name', sym)}) — Audited PDF Evidence Lookup"
    )
    if extracted_blocks and extracted_blocks[0]["lines"]:
        b0 = extracted_blocks[0]
        verdict = (
            f"Disclosed in {b0['filename']} p. {b0['page']} ({b0['heading']}"
            + (f" | {b0['units_meta']}" if b0["units_meta"] else "")
            + f"): {b0['lines'][0][:150]}"
        )
    elif extracted_blocks:
        b0 = extracted_blocks[0]
        verdict = f"Matched {b0['filename']} p. {b0['page']} ({b0['heading']}) — open the linked PDF page below to inspect the full table."
    else:
        verdict = (
            f"No explicit disclosure matching '{question}' was found in {sym}'s indexed annual reports. "
            f"Verify via primary regulator filings (CBK / IRA / EPRA / CMA / NSE Pillar 3)."
        )
        bullets.append(
            f"Evidence Gap Logged: '{question}' did not match an explicit table/note in {sym}'s indexed official PDFs — do not assume; check regulator/interim disclosures."
        )

    if concept and concept.get("analyst_check"):
        bullets.append(concept["analyst_check"])

    return {
        "category": f"AUDITED PDF EVIDENCE LOG — {(concept['title'] if concept else 'DEEP SEARCH').upper()}",
        "title": title,
        "verdict": verdict,
        "bullets": bullets,
        "pdf_citations": citations,
        "evidence_blocks": extracted_blocks,
    }
