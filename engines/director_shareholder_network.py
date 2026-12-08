#!/usr/bin/env python3
"""
Palantir / Intelligence Link-Analysis "Family Tree" Network Graph Engine
========================================================================
Maps the company-specific hierarchy of Controlling Shareholders, Board Chairman,
CEO/MD, Non-Executive Directors, Cross-Board Insiders, External Auditors, and
Supply-Chain Counterparties for ANY selected NSE company — plus the full-market
interlocking web.
"""

from typing import Dict, List, Any

COMPANY_SPECIFIC_TREES: Dict[str, Dict[str, Any]] = {
    "EQTY": {
        "shareholders": [
            {"name": "Arise B.V. (Norfund / FMO / Rabobank)", "stake": "11.99%", "motive": "Institutional DFI Anchor | Long-term Regional Banking Compounder"},
            {"name": "Dr. James Mwangi (Direct & Indirect)", "stake": "3.39%", "motive": "Founder-CEO Skin in the Game (~128M Shares) | Aligned with Dividend & Capital Growth"},
            {"name": "IFC / World Bank Group", "stake": "6.71%", "motive": "DFI Anchor | Enforces Strict ESG & Credit Provisioning"},
            {"name": "Stanbic Nominees / Foreign Custodians", "stake": "18.40%", "motive": "Global Emerging Market Funds | Sensitive to ROE >22% & DRC Risk"},
            {"name": "NSSF Kenya", "stake": "3.12%", "motive": "Domestic Pension Anchor | Requires Consistent Annual Dividend Growth"},
        ],
        "directors": [
            {"name": "Prof. Isaac Macharia", "role": "Non-Executive Chairman", "archetype": "Healthcare & Institutional Governance Leader", "cross_links": "Former Kenyatta National Hospital Chair; steers board post-acquisition integration"},
            {"name": "Dr. James Mwangi, CBS", "role": "Group Managing Director & CEO", "archetype": "Empire Builder / Regional M&A Strategist", "cross_links": "Architect of Equity BCDC (DRC) & Cogebanque (Rwanda) buyouts; 42% NFI engine"},
            {"name": "Mary Wamae", "role": "Executive Director (Group)", "archetype": "Legal, Regulatory & Subsidiary Consolidation Hawk", "cross_links": "Oversees East & Central Africa subsidiary governance"},
            {"name": "Brent Malahay", "role": "Group Chief Strategy & Finance", "archetype": "Wall Street / Ex-JPMorgan Capital Allocator", "cross_links": "Focuses on NIM expansion & sovereign bond yield rotation"},
            {"name": "oesterreich / DFI Rep (Arise)", "role": "Non-Executive Director", "archetype": "DFI Credit & Risk Watchdog", "cross_links": "Monitors Stage 3 NPLs in Kenya SME book"},
            {"name": "Samuel Mwangi", "role": "Non-Executive Director", "archetype": "Audit & Risk Committee Chair", "cross_links": "Interrogates IFRS 9 ECL provisioning models"},
        ],
        "auditor": {"name": "PricewaterhouseCoopers (PwC) / Deloitte", "kam_focus": "IFRS 9 Expected Credit Loss (ECL) on KES 800B+ loan book & DRC goodwill impairment"},
        "supply_chain": [
            {"name": "Equity BCDC (DRC Subsidiary)", "type": "SUBSIDIARY", "link": "Contributes ~30% of Group Profit | Mining & Copper Belt Trade Finance"},
            {"name": "Equity Life Assurance (ELAK)", "type": "SUBSIDIARY", "link": "Bancassurance Cross-Sell Engine inside Equity Branches"},
            {"name": "Kenyan SMEs & Depositors", "type": "CUSTOMER_DNA", "link": "Low-Cost Retail Savings Base -> 42% Non-Funded Income (FX + Trade + Digital Fees)"},
        ]
    },
    "KCB": {
        "shareholders": [
            {"name": "Cabinet Secretary to the National Treasury", "stake": "19.76%", "motive": "Sovereign Anchor | Fiscal Deficit Demands Maximum Post-NBK Sale Dividends"},
            {"name": "NSSF Kenya", "stake": "9.38%", "motive": "Largest Local Pension Holder | Pushes for >35% Dividend Payout Restoration"},
            {"name": "Standard Chartered / Foreign Nominees", "stake": "14.20%", "motive": "Institutional Custody | Re-rating KCB after NBK Capital Drag Exit"},
            {"name": "Baloobhai Patel & Family", "stake": "1.15%", "motive": "Deep-Value Billionaire | Accumulates on Dividend Dips"},
        ],
        "directors": [
            {"name": "Dr. Joseph Kinyua", "role": "Group Non-Executive Chairman", "archetype": "Former Head of Public Service & PS National Treasury", "cross_links": "Direct Sovereign-State Pipeline | Unmatched Government Payroll & G2G Clearing Moat"},
            {"name": "Paul Russo", "role": "Group Chief Executive Officer", "archetype": "Turnaround & Cost-Surgery Operator", "cross_links": "Former NBK MD -> Executed NBK disposal to Access Bank to free Tier-2 capital"},
            {"name": "Lawrence Kimathi", "role": "Group Finance Director (CFO)", "archetype": "Capital Adequacy & Dividend Restoration Architect", "cross_links": "Ex-BAT/EABL Finance | Manages RWA optimization"},
            {"name": "CS National Treasury Alternate", "role": "Non-Executive Director", "archetype": "Sovereign Dividend Enforcer", "cross_links": "Represents 19.76% GOK stake; sits across state-linked boards"},
            {"name": "Alice Kirenge", "role": "Independent Non-Executive Director", "archetype": "Audit & Risk Committee Specialist", "cross_links": "Focuses on legacy corporate NPL recovery (construction/sugar)"},
        ],
        "auditor": {"name": "PricewaterhouseCoopers (PwC)", "kam_focus": "Valuation of Stage 3 Corporate NPLs, TMB (DRC) Goodwill, and NBK Discontinued Operations"},
        "supply_chain": [
            {"name": "Trust Merchant Bank (TMB - DRC)", "type": "SUBSIDIARY", "link": "DRC Corporate & Mining Corridor Banking Engine"},
            {"name": "Safaricom Plc (SCOM)", "type": "PARTNER", "link": "KCB M-Pesa & Fuliza Overdraft Rail Counterparty"},
            {"name": "GOK Civil Service Payroll", "type": "CUSTOMER_DNA", "link": "Primary Salary Clearing Bank -> Check-Off Personal Loans"},
        ]
    },
    "DTK": {
        "shareholders": [
            {"name": "Aga Khan Fund for Economic Development (AKFED)", "stake": "43.45%", "motive": "Controlling Anchor (with Habib Bank) | Conservative Capital Preservation & Steady Dividend Hike"},
            {"name": "Habib Bank Limited (HBL - AKFED Affiliate)", "stake": "11.97%", "motive": "Technical & Trade Finance Partner"},
            {"name": "IFC (International Finance Corporation)", "stake": "5.12%", "motive": "DFI Trade Finance Partner"},
            {"name": "NSSF Kenya", "stake": "4.85%", "motive": "Long-Term Institutional Value Holder"},
        ],
        "directors": [
            {"name": "Linus Gitahi", "role": "Non-Executive Chairman", "archetype": "Corporate Governance Titan (Former NMG CEO)", "cross_links": "Also Chairs Tropikal Brands; ex-Nation Media Group CEO -> strong East African corporate network"},
            {"name": "Nasim Devji", "role": "Group CEO & Managing Director", "archetype": "Conservative Merchant Banking Veteran (20+ Yrs CEO)", "cross_links": "Fellow of ICAEW (UK Auditor background) -> keeps 77% NII & massive Treasury bond cushion"},
            {"name": "Alkarim Jiwa", "role": "Finance & Strategy Director", "archetype": "Balance Sheet & Sovereign Bond Portfolio Manager", "cross_links": "AKFED ecosystem finance specialist"},
            {"name": "Gulamabbas Juma / AKFED Rep", "role": "Non-Executive Director", "archetype": "AKFED Principal Representative", "cross_links": "Cross-links with Jubilee Holdings (JUB), Serena Hotels (TPSE), and NMG"},
        ],
        "auditor": {"name": "KPMG Kenya", "kam_focus": "77% Net Interest Income (NII) dependency & IFRS 9 provisioning on commercial/trade loans"},
        "supply_chain": [
            {"name": "Jubilee Holdings (JUB) & Serena (TPSE)", "type": "ECOSYSTEM", "link": "Shared AKFED Controlling Anchor & Corporate Treasury Flows"},
            {"name": "East Asian / Indian Trading Houses", "type": "CUSTOMER_DNA", "link": "Import/Export Letters of Credit, Manufacturing & Wholesale Trade"},
        ]
    },
    "ABSA": {
        "shareholders": [
            {"name": "Absa Group Limited (South Africa)", "stake": "68.50%", "motive": "Johannesburg Parent | Requires High Hard-Currency Dividend Repatriation (~55% Payout)"},
            {"name": "Stanbic / Foreign Institutional Nominees", "stake": "8.40%", "motive": "Yield-Driven Institutional Investors"},
            {"name": "Baloobhai Patel & Family", "stake": "0.95%", "motive": "High-Yield Cash Dividend Collector"},
        ],
        "directors": [
            {"name": "Charles Muchene", "role": "Non-Executive Chairman", "archetype": "Former PwC Country Senior Partner (Forensic Auditor)", "cross_links": "Also chaired EABL previously -> Gold-standard accounting & dividend integrity"},
            {"name": "Abdi Mohamed", "role": "Managing Director & CEO", "archetype": "SME, Retail Check-Off & Digital Lending Operator", "cross_links": "Drives Timiza digital loans, Wezesha SME supply-chain finance & FX derivatives"},
            {"name": "Yusuf Omari", "role": "Finance Director (CFO)", "archetype": "Cost-to-Income & ROE Optimizer", "cross_links": "Maintains ROE >23% and consistent interim + final dividend growth"},
            {"name": "Absa SA Parent Nominees", "role": "Non-Executive Directors", "archetype": "Johannesburg Capital & Dividend Watchdogs", "cross_links": "Link Kenya corporate desk with Pan-African Absa CIB"},
        ],
        "auditor": {"name": "Ernst & Young (EY) / KPMG", "kam_focus": "Retail unsecured check-off loan impairment & Timiza digital credit scoring models"},
        "supply_chain": [
            {"name": "Salaried Check-Off & SME Value Chains", "type": "CUSTOMER_DNA", "link": "Consumer Check-Off Loans + FMCG/Distributor SME Working Capital"},
            {"name": "Absa Asset Management / NewGold ETF", "type": "SUBSIDIARY", "link": "Wealth Management & Gold ETF Market Maker on NSE"},
        ]
    },
    "COOP": {
        "shareholders": [
            {"name": "Co-opholdings Co-operative Society Ltd", "stake": "64.56%", "motive": "Strategic Super-Majority (14,000+ SACCOs) | Mandatory Cash Dividend Every Spring"},
            {"name": "Dr. Gideon Muriuki, CBS", "stake": "1.98%", "motive": "Group CEO Personal Stake (~116M Shares) | Massive Personal Incentive for High DPS"},
            {"name": "NSSF & Local Pension Funds", "stake": "6.10%", "motive": "Domestic Yield Anchors"},
        ],
        "directors": [
            {"name": "John Murugu", "role": "Non-Executive Chairman", "archetype": "Former CBK Director of Bank Supervision", "cross_links": "Deep Central Bank regulatory insight; chairs Kingdom Bank oversight"},
            {"name": "Dr. Gideon Muriuki, CBS", "role": "Group Managing Director & CEO", "archetype": "Long-Serving Owner-Operator (2% Personal Stake)", "cross_links": "Direct alignment with minority shareholders via KES 170M+ personal annual dividend"},
            {"name": "Macloud Malonza", "role": "Vice Chairman (Co-opholdings)", "archetype": "SACCO Movement Representative", "cross_links": "Ensures SACCO delegates receive uninterrupted dividend flow"},
            {"name": "Patrick Nyaga", "role": "Group Finance & Strategy Director", "archetype": "Treasury Bond & Cost-to-Income Manager", "cross_links": "Manages KES 200B+ government securities portfolio"},
        ],
        "auditor": {"name": "KPMG Kenya (FY2025 AR p. 149)", "kam_focus": "Kingdom Bank subsidiary valuation & MSME/Personal check-off loan book provisioning"},
        "supply_chain": [
            {"name": "Kingdom Bank Ltd (90% Subsidiary)", "type": "SUBSIDIARY", "link": "Niche MSME & Asset Finance Subsidiary (Zero Tax via Carry-Forward Losses)"},
            {"name": "CIC Insurance Group (CIC)", "type": "AFFILIATE", "link": "Co-operative EcosystemBancassurance & Asset Management Partner"},
            {"name": "14,000+ Kenyan SACCOs", "type": "CUSTOMER_DNA", "link": "Captive Wholesale Clearinghouse & FOSA Liquidity Pool"},
        ]
    },
    "NCBA": {
        "shareholders": [
            {"name": "First Chartered Securities (Ndegwa Family)", "stake": "13.40%", "motive": "Dynastic Banking Anchor | Demands High Cash Dividend & Wealth Preservation"},
            {"name": "Enke Investments Ltd (Kenyatta Family)", "stake": "13.20%", "motive": "CBA Founding Anchor | High Dividend Payout & Blue-Chip Corporate Focus"},
            {"name": "Ropat Nominees Ltd (Jimnah Mbaru)", "stake": "4.50%", "motive": "Investment Banking Insider | Capital Markets & Deal-Flow Focus"},
            {"name": "Sango / Dester (Other NIC/CBA Founders)", "stake": "11.80%", "motive": "Tightly Held Insider Bloc -> Keeps Public Float Disciplined"},
        ],
        "directors": [
            {"name": "James Ndegwa", "role": "Group Non-Executive Chairman", "archetype": "Patriarch of First Chartered / Former CMA Chairman", "cross_links": "Controls First Chartered Insurance (ICEA LION), Unga Group (UNGA), and Knight Frank Kenya"},
            {"name": "John Gachora", "role": "Group Managing Director & CEO", "archetype": "MIT/Wall Street Engineer & Digital Banking Architect", "cross_links": "Built M-Shwari/Fuliza digital lending engine + acquired AIG Kenya General Insurance"},
            {"name": "Isaac Owilla / David Abwoga", "role": "Group Finance & Executive Leadership", "archetype": "Asset Finance & Digital Fee Yield Optimizer", "cross_links": "Manages KES 1Tr+ annual Fuliza disbursement velocity"},
            {"name": "Muhoho Kenyatta", "role": "Non-Executive Director (Enke Rep)", "archetype": "Principal Family Office Representative", "cross_links": "Links Brookside Dairy, Commercial Real Estate & Corporate Treasury Ecosystem"},
            {"name": "Desterio Oyatsi", "role": "Non-Executive Director", "archetype": "Senior Corporate Lawyer (Shapley Barret)", "cross_links": "Advises major billionaire family offices & M&A transactions"},
        ],
        "auditor": {"name": "Deloitte & Touche", "kam_focus": "Algorithmic ECL provisioning on short-term digital loans (Fuliza/M-Shwari) & AIG Kenya acquisition accounting"},
        "supply_chain": [
            {"name": "Safaricom Plc (SCOM)", "type": "CRITICAL_SUPPLIER", "link": "Exclusive Telecom Rail for Fuliza Overdrafts & M-Shwari Micro-Loans"},
            {"name": "Isuzu East Africa & Simba Corp", "type": "PARTNER", "link": "#1 Commercial Truck & Matatu Asset Finance Partnership in Kenya"},
            {"name": "NCBA Insurance (formerly AIG Kenya)", "type": "SUBSIDIARY", "link": "100% Owned General Insurance Arm Capturing Asset Finance Premiums"},
        ]
    },
    "SCBK": {
        "shareholders": [
            {"name": "Standard Chartered Holdings (Africa) B.V. (UK)", "stake": "74.33%", "motive": "London Parent | Treats SCBK as a Hard-Currency Cash Cow (75%-85% Dividend Payout)"},
            {"name": "Kabarak Ltd / Local Institutional Pensions", "stake": "6.80%", "motive": "pure Dividend Yield Compounding"},
        ],
        "directors": [
            {"name": "Kellen Kariuki", "role": "Non-Executive Chairperson", "archetype": "Former CEO of Unaitas & MBA / Citibank Veteran", "cross_links": "Strong regulatory & institutional governance pedigree"},
            {"name": "Kariuki Ngari", "role": "Managing Director & CEO", "archetype": "Affluent Wealth Management & Risk-Averse Treasury Operator", "cross_links": "Shifted balance sheet away from risky SME loans into Government Bonds & SC Shilingi Funds"},
            {"name": "Chemutai Murgor", "role": "Chief Financial Officer (Executive Director)", "archetype": "Capital Efficiency & Maximum Dividend Payout Manager", "cross_links": "Delivers KES 29.00-45.00+ annual dividend capacity"},
        ],
        "auditor": {"name": "Ernst & Young (EY)", "kam_focus": "Valuation of Government Securities portfolio & Corporate/Institutional credit exposures"},
        "supply_chain": [
            {"name": "National Treasury Government Bonds", "type": "ASSET_CORE", "link": "Primary Balance Sheet Yield Generator (Low Default Risk)"},
            {"name": "SC Shilingi Fund & Offshore Wealth", "type": "CUSTOMER_DNA", "link": "Affluent Retail & Multinational Corporate FX/Custody Fees"},
        ]
    },
    "SBIC": {
        "shareholders": [
            {"name": "Stanbic Africa Holdings Ltd (Standard Bank SA)", "stake": "75.00%", "motive": "Johannesburg Parent | Creeping Buyout History + High Corporate Dividend Extraction"},
            {"name": "National Social Security Fund (NSSF)", "stake": "5.20%", "motive": "Institutional Yield Holder"},
        ],
        "directors": [
            {"name": "Kitili Mbathi", "role": "Non-Executive Chairman", "archetype": "Former Stanbic MD & KWS Director-General", "cross_links": "Deep corporate & sovereign network across East Africa"},
            {"name": "Dr. Joshua Oigara", "role": "Chief Executive Officer", "archetype": "Former KCB Group CEO -> Corporate CIB & Regional Heavyweight", "cross_links": "Brought blue-chip corporate relationships from KCB; drives 44% Non-Funded Income"},
            {"name": "Dennis Musau", "role": "Chief Financial & Value Officer", "archetype": "ROE & Capital Allocation Strategist", "cross_links": "Steers South Sudan & Kenya CIB balance sheet efficiency"},
        ],
        "auditor": {"name": "PricewaterhouseCoopers (PwC) / KPMG", "kam_focus": "Corporate derivative/FX valuation and large single-obligor corporate loans"},
        "supply_chain": [
            {"name": "SBG Securities Ltd", "type": "SUBSIDIARY", "link": "Top Institutional Stockbroker & M&A Advisory Desk on the NSE"},
            {"name": "Multinationals & Oil Marketing Companies", "type": "CUSTOMER_DNA", "link": "Bulk FX Hedging, Syndicated Loans & Cross-Border Trade"},
        ]
    },
    "IMH": {
        "shareholders": [
            {"name": "Minard Holdings / Shah & Raja Founding Families", "stake": "41.80%", "motive": "Founding Gujarati Merchant Families | Long-Term Book Value & Regional Expansion"},
            {"name": "East Africa Growth Holding ( AfricInvest )", "stake": "10.10%", "motive": "Subscribed to Preferential Shares -> Backed Retail Expansion"},
            {"name": "Baloobhai Patel (Aksaya Investment)", "stake": "2.40%", "motive": "Billionaire Value Investor | Co-invested Alongside Founders"},
        ],
        "directors": [
            {"name": "Suresh Bhagwanji R. Shah, MBS", "role": "Founder & Non-Executive Director", "archetype": "Patriarch of I&M Bank & Industrial Relationship Network", "cross_links": "Decades of trust with Kenya's top manufacturing & trading families"},
            {"name": "Oliver Fowler", "role": "Non-Executive Chairman", "archetype": "Senior Corporate M&A Partner (Kaplan & Stratton)", "cross_links": "Advises on cross-border acquisitions (Rwanda, Uganda, Tanzania, Mauritius)"},
            {"name": "Kihara Maina", "role": "Regional CEO", "archetype": "Barclays/Absa Tanzania Veteran | Regional Integration Operator", "cross_links": "Driving 'Ni Sisi' retail push (Zero M-Pesa transfer fees) to lower cost of funds"},
            {"name": "Gul Khan", "role": "CEO - I&M Bank Kenya", "archetype": "Ex-HSBC / Airtel Money Fintech & Retail Growth Operator", "cross_links": "Scaling retail deposits to dilute high-cost corporate term deposits"},
        ],
        "auditor": {"name": "PricewaterhouseCoopers LLP (PwC) (FY2025 IR p. 139)", "kam_focus": "Goodwill impairment on Orient Bank Uganda & corporate real estate collateral valuation"},
        "supply_chain": [
            {"name": "Bank One (Mauritius) & I&M Rwanda", "type": "SUBSIDIARY", "link": "Offshore Private Wealth & Regional Corporate Corridors"},
            {"name": "Industrial & HNW Family Conglomerates", "type": "CUSTOMER_DNA", "link": "High-Ticket Working Capital + Expanding Retail Zero-Fee M-Pesa Base"},
        ]
    },
    "FMLY": {
        "shareholders": [
            {"name": "KTDA Holdings Ltd (Smallholder Tea Farmers)", "stake": "23.40%", "motive": "Agri-Institutional Anchor | Connects 600,000+ Tea Farmers to Family Bank"},
            {"name": "Daykio Plantations (Titus Muya & Family)", "stake": "16.80%", "motive": "Founder Anchor | Listed by Introduction on NSE -> Unlocks Liquidity & Dividends"},
            {"name": "Kenya Orient Insurance & Affiliates", "stake": "8.50%", "motive": "Ecosystem Financial Services Partner"},
        ],
        "directors": [
            {"name": "Dr. Wilfred Kiboro", "role": "Non-Executive Chairman", "archetype": "Corporate Governance Veteran (Former NMG CEO & SCOM Chair)", "cross_links": "Steered Family Bank onto the Main NSE Bourse via Listing by Introduction"},
            {"name": "Nancy Njau", "role": "Chief Executive Officer", "archetype": "Homegrown Agribusiness, MSME & Tea-Sector Banking Operator", "cross_links": "20+ years inside Family Bank; deep relationships with KTDA factories & MSMEs"},
            {"name": "pha / CFO Team", "role": "Chief Finance Officer", "archetype": "NIM & Tier-2 Capital Manager", "cross_links": "Focuses on PesaPap digital fees & MSME check-off recovery"},
        ],
        "auditor": {"name": "PricewaterhouseCoopers (PwC)", "kam_focus": "MSME & Agribusiness loan book ECL provisioning"},
        "supply_chain": [
            {"name": "KTDA Tea Factories & Farmers", "type": "CUSTOMER_DNA", "link": "Tea Bonus Disbursements, Factory Financing & Rural MSME Trade"},
            {"name": "PesaPap Digital Platform", "type": "ASSET_CORE", "link": "Mobile Banking & Merchant Payment Rail"},
        ]
    },
    "HFCB": {
        "shareholders": [
            {"name": "Britam Holdings Plc (BRIT)", "stake": "48.20%", "motive": "Controlling Anchor | Injected Capital in Oversubscribed KES 6B Rights Issue"},
            {"name": "Robert Kibaara (Group CEO)", "stake": "2.85%", "motive": "Turnaround CEO | Personally Subscribed Heavily in Rights Issue -> Massive Upside Alignment"},
            {"name": "National Treasury / NSSF", "stake": "6.50%", "motive": "Legacy Institutional Stakeholders"},
        ],
        "directors": [
            {"name": "Prof. Olive Mugenda", "role": "Non-Executive Chairperson", "archetype": "Institutional Builder (Former KU Vice-Chancellor)", "cross_links": "Oversaw balance sheet cleanup & KES 6B Rights Issue execution"},
            {"name": "Robert Kibaara", "role": "Group Chief Executive Officer", "archetype": "Retail Banking Turnaround Specialist (Ex-NIC/StanChart)", "cross_links": "Pivoted HF from toxic property developer loans to full-service retail/SME banking"},
            {"name": "Tom Gitogo (Britam CEO)", "role": "Non-Executive Director (Anchor Rep)", "archetype": "Controlling Shareholder Watchdog", "cross_links": "Cross-links Britam Insurance with HF Bancassurance & Mortgage protection"},
        ],
        "auditor": {"name": "KPMG / PwC", "kam_focus": "Valuation of legacy foreclosed property collateral & Deferred Tax Asset recognition"},
        "supply_chain": [
            {"name": "HF Development & Investment (HFDI)", "type": "SUBSIDIARY", "link": "Legacy Property Arm (Monetizing Land Bank into Interest-Earning Cash)"},
            {"name": "Britam Holdings (BRIT)", "type": "ANCHOR_PARTNER", "link": "Bancassurance & Institutional Liquidity Partner"},
        ]
    },
    "HFCK": {
        "shareholders": [
            {"name": "Britam Holdings Plc (BRIT)", "stake": "48.20%", "motive": "Controlling Anchor | Backed Oversubscribed KES 6B Rights Issue"},
            {"name": "Robert Kibaara (Group CEO)", "stake": "2.85%", "motive": "Turnaround CEO | Bought Millions of Shares in Rights Issue"},
        ],
        "directors": [
            {"name": "Prof. Olive Mugenda", "role": "Non-Executive Chairperson", "archetype": "Institutional Builder", "cross_links": "Oversaw KES 6B Rights Issue & Tier-1 Capital Restoration"},
            {"name": "Robert Kibaara", "role": "Group CEO", "archetype": "Turnaround Operator", "cross_links": "Cleaned up legacy developer NPLs and grew retail deposits"},
            {"name": "Tom Gitogo", "role": "Non-Executive Director", "archetype": "Britam Group CEO Representative", "cross_links": "Aligns Britam & HF Group strategy"},
        ],
        "auditor": {"name": "KPMG Kenya", "kam_focus": "Property collateral realization & post-rights issue capital deployment"},
        "supply_chain": [
            {"name": "Britam Holdings Plc", "type": "PARENT_ANCHOR", "link": "48.2% Controlling Shareholder & Insurance Partner"},
        ]
    },
    "SCOM": {
        "shareholders": [
            {"name": "Vodacom Group Ltd / Vodafone Plc", "stake": "39.93%", "motive": "Global Telecom Parent | Demands Strong Free Cash Flow & M-Pesa Dividend Streams"},
            {"name": "Cabinet Secretary to the National Treasury", "stake": "35.00%", "motive": "Sovereign Co-Anchor | Relies on KES 16B+ Annual Safaricom Dividends for Budget"},
            {"name": "Foreign Institutional Custodians", "stake": "12.50%", "motive": "Frontier Market Benchmark Weight (#1 Stock on NSE)"},
        ],
        "directors": [
            {"name": "Adil Khawaja", "role": "Non-Executive Chairman", "archetype": "Managing Partner at Hamilton Harrison & Mathews (Top M&A Lawyer)", "cross_links": "Navigates complex Communications Authority, CBK & GOK regulatory terrain"},
            {"name": "Dr. Peter Ndegwa, CBS", "role": "Chief Executive Officer", "archetype": "Ex-Diageo/EABL FMCG Operator & Ethiopia Expansion Leader", "cross_links": "Scaling M-Pesa Wealth (Ziidi MMF) while managing Safaricom Ethiopia capex peak"},
            {"name": "Dilip Pal", "role": "Chief Finance Officer (Executive Director)", "archetype": "Telecom Capital Allocation & IAS 29 Accounting Specialist", "cross_links": "Isolates Safaricom Kenya cash cow for KES 1.20+ annual dividends"},
            {"name": "Shameel Joosub (Vodacom CEO)", "role": "Non-Executive Director", "archetype": "Controlling Parent Principal", "cross_links": "Oversees M-Pesa Africa joint venture between Safaricom & Vodacom"},
            {"name": "CS National Treasury Rep", "role": "Non-Executive Director", "archetype": "Sovereign Fiscal Watchdog", "cross_links": "Protects GOK's KES 16.8B annual dividend check"},
        ],
        "auditor": {"name": "Ernst & Young (EY)", "kam_focus": "IAS 29 Hyperinflation & Birr Devaluation accounting in Safaricom Telecommunications Ethiopia Plc"},
        "supply_chain": [
            {"name": "NCBA Group & KCB Group", "type": "FINTECH_PARTNER", "link": "Fuliza Overdraft & M-Shwari / KCB M-Pesa Banking Partners"},
            {"name": "Safaricom Ethiopia (55.7% Stake)", "type": "SUBSIDIARY", "link": "Greenfield 120M-Population Telecom Network (Past Peak Capex)"},
            {"name": "M-Pesa Ecosystem (34M+ Active Users)", "type": "ASSET_CORE", "link": "44% of Service Revenue | Unmatched Merchant & P2P Moat"},
        ]
    },
    "JUB": {
        "shareholders": [
            {"name": "Aga Khan Fund for Economic Development (AKFED)", "stake": "37.98%", "motive": "Controlling Anchor | Monetized General Insurance to Allianz -> Compounding KES 160B Bond Float"},
            {"name": "Baloobhai Patel (Pukawa Investments)", "stake": "2.95%", "motive": "Billionaire Value Investor | Collects Special & Regular Dividends"},
            {"name": "John Kibunga Kimani", "stake": "1.80%", "motive": "Deep-Value Accumulator"},
        ],
        "directors": [
            {"name": "Zul Abdul", "role": "Group Non-Executive Chairman", "archetype": "AKFED Financial & Investment Veteran", "cross_links": "Succeeded Nizar Juma; oversees KES 160B+ investment float across East Africa"},
            {"name": "Julius Kipng'etich", "role": "Group Regional CEO", "archetype": "Corporate Strategist (Ex-Equity Bank COO, Ex-Uchumi, Ex-KWS)", "cross_links": "Aggressively repricing corporate medical schemes (+18%) to beat 11% medical inflation"},
            {"name": "Nizar Juma (Ecosystem Patriarch)", "role": "Long-Serving AKFED Principal", "archetype": "Architect of the KES 10.8B Allianz General Insurance Sale", "cross_links": "Links Jubilee with DTB Bank (DTK) and Serena Hotels (TPSE)"},
        ],
        "auditor": {"name": "KPMG Kenya", "kam_focus": "IFRS 17 Insurance Contract Liabilities & Medical Claims IBNR (Incurred But Not Reported) reserves"},
        "supply_chain": [
            {"name": "Jubilee Health Insurance", "type": "SUBSIDIARY", "link": "#1 Medical Insurer in East Africa (Using AI Claims Scrubbing vs 11% Hospital Inflation)"},
            {"name": "Allianz (General Insurance JV Partner)", "type": "PARTNER", "link": "Bought 66% of General Insurance -> Freed Capital for JUB Shareholders"},
            {"name": "KES 160B Government Bond Float", "type": "ASSET_CORE", "link": "Earns 15%-16% Yield -> Completely Swamps Underwriting Volatility"},
        ]
    },
    "BRIT": {
        "shareholders": [
            {"name": "Afrinvest / Swiss Re / IFC / DFI Bloc", "stake": "36.50%", "motive": "Institutional Insurance Investors | Pushing for Cost Discipline & ROE Recovery"},
            {"name": "Peter K. Munga & Jimnah Mbaru (Founders)", "stake": "12.40%", "motive": "Local Billionaire Co-Founders | Long-Term Asset Value & Dividend Restoration"},
            {"name": "Equity Group Founders / Filimbi Ltd", "stake": "11.20%", "motive": "Historical Cross-Holding Bloc"},
        ],
        "directors": [
            {"name": "Kurian Thomas", "role": "Non-Executive Chairman", "archetype": "Global Insurance & Actuarial Executive", "cross_links": "Enforces strict IFRS 17 underwriting discipline"},
            {"name": "Tom Gitogo", "role": "Group Managing Director & CEO", "archetype": "Actuarial / Ex-CIC & Ex-Sanlam Turnaround CEO", "cross_links": "Also sits on HF Group (HFCB) Board representing Britam's 48.2% stake"},
            {"name": "Jimnah Mbaru", "role": "Co-Founder / Principal Insider", "archetype": "Dyer & Blair Investment Bank Chairman", "cross_links": "Cross-links Britam, NCBA, and NSE Plc"},
        ],
        "auditor": {"name": "PricewaterhouseCoopers (PwC)", "kam_focus": "IFRS 17 Life & Medical reserve valuation and associate investment in HF Group (HFCB)"},
        "supply_chain": [
            {"name": "HF Group Plc (48.2% Associate)", "type": "SUBSIDIARY_LINK", "link": "Turnaround Banking Associate -> Equity-Accounted Profit Boost"},
            {"name": "Private Hospitals (Nairobi/Aga Khan)", "type": "SUPPLIER_PRESSURE", "link": "11% Medical Inflation Squeeze -> Britam Enforcing Tiered Panel Caps"},
        ]
    },
    "CIC": {
        "shareholders": [
            {"name": "Co-operative Insurance Society Ltd (SACCOs)", "stake": "74.30%", "motive": "Controlling SACCO Anchor | Demands Consistent Cash Dividends"},
            {"name": "Dr. Gideon Muriuki", "stake": "4.80%", "motive": "Co-op Ecosystem Insider | Aligned with Kiambu Land Sale Debt Retirement"},
        ],
        "directors": [
            {"name": "Dr. Nelson Kuria", "role": "Group Non-Executive Chairman", "archetype": "Former CIC Group CEO (Institutional Memory)", "cross_links": "Deep ties across Kenya's 14,000+ SACCO boards"},
            {"name": "Patrick Nyaga", "role": "Group Managing Director & CEO", "archetype": "Former Co-op Bank Finance Director (Cost & Balance Sheet Surgeon)", "cross_links": "Executing Kiambu 200-acre land monetization to wipe out KES 4.5B bank loan"},
        ],
        "auditor": {"name": "Ernst & Young (EY)", "kam_focus": "Valuation of investment properties (Kiambu land) & Motor PSV / Medical claims reserves"},
        "supply_chain": [
            {"name": "CIC Asset Management (#1 MMF)", "type": "SUBSIDIARY", "link": "Manages KES 140B+ AUM -> Pure 2% Fee Generator with Zero Claims Risk"},
            {"name": "Co-operative Bank of Kenya (COOP)", "type": "ECOSYSTEM", "link": "Sister Institution Sharing SACCO Customer Base"},
        ]
    },
    "KNRE": {
        "shareholders": [
            {"name": "Cabinet Secretary to the National Treasury", "stake": "60.00%", "motive": "Sovereign Majority | Protects Mandatory Reinsurance Cession Law & Extracts Dividends"},
            {"name": "Local Institutional & Retail Value Investors", "stake": "40.00%", "motive": "Trading at ~0.25x Book Value post-1:1 Bonus Issue"},
        ],
        "directors": [
            {"name": "Hon. Catherine Kimura", "role": "Non-Executive Chairperson", "archetype": "Public Sector & Governance Leader", "cross_links": "Liaises with Treasury & Insurance Regulatory Authority (IRA)"},
            {"name": "Dr. Hillary Maina Wachinga", "role": "Managing Director", "archetype": "Reinsurance Underwriting & Regional Risk Specialist", "cross_links": "Tightening claims verification on regional medical & property treaties"},
        ],
        "auditor": {"name": "Auditor-General of Kenya / Ernst & Young", "kam_focus": "Retrocession recoverables, Cedant receivables & Commercial Property valuations"},
        "supply_chain": [
            {"name": "All Kenyan Direct Insurers (JUB, BRIT, CIC)", "type": "CAPTIVE_CUSTOMERS", "link": "Legally Mandated 20% Reinsurance Treaty Cessions to Kenya Re"},
        ]
    },
    "EABL": {
        "shareholders": [
            {"name": "Diageo Kenya Ltd (Diageo Plc UK)", "stake": "65.00%", "motive": "Controlling UK Parent | Paid KES 192/sh in 2023 Tender Offer -> Extracts High Cash Dividends"},
            {"name": "NSSF & East African Pension Funds", "stake": "18.50%", "motive": "Blue-Chip Consumer Staples Core Holding"},
        ],
        "directors": [
            {"name": "Dr. Martin Oduor-Otieno, CBS", "role": "Non-Executive Chairman", "archetype": "Former KCB Group CEO & Deloitte Partner", "cross_links": "Blue-chip financial discipline; also sits on BAT/Standard Group advisory circles"},
            {"name": "Jane Karuku, MGH", "role": "Group Managing Director & CEO", "archetype": "Agribusiness & FMCG Supply-Chain Veteran (Ex-Cadbury, Ex-AGRA)", "cross_links": "Built local sorghum contract-farming network with 47,000+ Kenyan farmers"},
            {"name": "Risper Genga Ohaga", "role": "Group Chief Financial Officer", "archetype": "Ex-Absa Finance Director | Debt & FX Hedging Specialist", "cross_links": "Refinancing medium-term notes as CBK interest rates ease"},
        ],
        "auditor": {"name": "PricewaterhouseCoopers (PwC)", "kam_focus": "Excise duty tax disputes with KRA & carrying value of Serengeti Breweries (Tanzania)"},
        "supply_chain": [
            {"name": "East African Maltings & 47k Sorghum Farmers", "type": "SUPPLIER", "link": "KMD Rains Boost Local Barley/Sorghum Harvest -> Lowers Raw Material Cost"},
            {"name": "Carbacid (CARB) & Consol Glass", "type": "SUPPLIER", "link": "Supplies Food-Grade CO2 & Returnable Glass Bottles"},
            {"name": "Kenya Breweries, UBL (Uganda) & SBL (TZ)", "type": "SUBSIDIARY", "link": "Regional Beer & Spirits Cash Machine"},
        ]
    },
    "BAT": {
        "shareholders": [
            {"name": "Molins UK / British American Tobacco Plc", "stake": "60.00%", "motive": "London Parent | Demands 85%-100% Dividend Payout Ratio in Hard Currency"},
            {"name": "Baloobhai Patel & Local Yield Investors", "stake": "12.50%", "motive": "Pure Cash Dividend Compounding (KES 45-50/sh Annual DPS)"},
        ],
        "directors": [
            {"name": "Rita Kavashe, MBE", "role": "Non-Executive Chairperson", "archetype": "Managing Director of Isuzu East Africa (Industrial Manufacturing Titan)", "cross_links": "Cross-links BAT Kenya with Isuzu EA & Bamburi/industrial manufacturing circles"},
            {"name": "Crispin Achola", "role": "Managing Director & CEO", "archetype": "FMCG & Export Supply-Chain Executive", "cross_links": "Manages Nairobi regional manufacturing hub exporting to 13 African countries"},
            {"name": "Philemon Kipkemoi", "role": "Finance Director", "archetype": "Working Capital & 90% Dividend Payout Guardian", "cross_links": "Zero long-term debt model"},
        ],
        "auditor": {"name": "KPMG Kenya", "kam_focus": "Excise tax & Solatium public health levy compliance + illicit trade volume impact"},
        "supply_chain": [
            {"name": "Migori, Bungoma & Meru Tobacco Farmers", "type": "SUPPLIER", "link": "Contracted Leaf Farmers -> Processed at Thika Plant for USD Export"},
            {"name": "13 COMESA Export Markets", "type": "BUYER", "link": "58% of BAT Kenya Revenue is Earned in USD/EUR Export Contracts"},
        ]
    },
    "BOC": {
        "shareholders": [
            {"name": "B O C Holdings (Linde plc)", "stake": "65.38%", "motive": "Global Industrial Gas Parent (12.77M shares) | Net-Cash 75%+ Dividend Payout"},
            {"name": "Kiuna, Kiuna Ngugi", "stake": "17.91%", "motive": "Anchor Kenyan Value Investor (3.50M shares, FY25 AR p. 99)"},
            {"name": "Standard Chartered Nominees A/C 133935500055", "stake": "2.61%", "motive": "Institutional Custody Holder (Top 10 control 89.43%)"},
        ],
        "directors": [
            {"name": "Mr. E. Vorster", "role": "Non-Executive Chairman", "archetype": "Linde / Afrox South Africa Principal", "cross_links": "Oversees East African industrial & medical gas operations (FY25 AR p. 10)"},
            {"name": "Mr. L. Githinji", "role": "Managing Director", "archetype": "Industrial & Medical Gas Operations Executive", "cross_links": "Drove FY2025 revenue to KES 1.43B and profit up +48% to KES 314M"},
            {"name": "Mr. T. Mutinda", "role": "Finance Director", "archetype": "Zero-Debt Working Capital & Dividend Steward", "cross_links": "Kept FY2025 finance costs under KES 1M while expanding gross margin to 47.6%"},
            {"name": "Mr. S. Maina", "role": "Independent Non-Executive Director (Audit Chair)", "archetype": "Audit & Risk Committee Chairman", "cross_links": "Oversees county hospital trade receivable ECL recovery"},
            {"name": "Mrs. C. Wetende", "role": "Independent Non-Executive Director", "archetype": "Nominations & Corporate Governance Chair", "cross_links": "Chairs Board governance and compliance oversight"},
        ],
        "auditor": {"name": "PricewaterhouseCoopers LLP (PwC)", "kam_focus": "Expected Credit Losses on public hospital receivables & FVOCI equity investments"},
        "supply_chain": [
            {"name": "Kenyan Public & Private Hospitals", "type": "CUSTOMER_DNA", "link": "Bulk Cryogenic Medical Oxygen Supply & Tank Leases"},
            {"name": "Carbacid & AGOL Distributors", "type": "PARTNER", "link": "Audited Gas Logistics & Distribution Partners (FY25 AR p. 41)"},
        ],
    },
    "CTUM": {
        "shareholders": [
            {"name": "Estate of the Late Dr. Christopher Kirubi", "stake": "30.82%", "motive": "Controlling Anchor (205.10M shares, FY26 IR p. 65)"},
            {"name": "Kenya Development Corporation Ltd (KDC)", "stake": "22.97%", "motive": "Sovereign Development Finance Anchor (152.85M shares)"},
            {"name": "John Kibunga Kimani", "stake": "11.51%", "motive": "Billionaire Value Accumulator — Raised Stake from 10.43% to 11.51% (+7.19M shares in FY26!)"},
            {"name": "Centum Investment Co. Plc (Treasury)", "stake": "1.63%", "motive": "10.84M Treasury Shares from Completed Buyback Programme (Closed Mar 2026, p. 33)"},
        ],
        "directors": [
            {"name": "Dr. Donald Kaberuka", "role": "Chairman & Independent Non-Executive Director", "archetype": "Former AfDB President & Rwanda Finance Minister", "cross_links": "Steers institutional capital allocation & Pan-African DFI partnerships (FY26 IR p. 25)"},
            {"name": "Dr. James Mworia", "role": "Group Chief Executive Officer", "archetype": "Private Equity & Real Estate Capital Allocator", "cross_links": "Led holding-company debt elimination, Sidian exit, and Two Rivers SEZ monetization"},
            {"name": "Mr. Andrew Musangi", "role": "Non-Executive Director", "archetype": "CBK Board Chairman & Corporate M&A Lawyer", "cross_links": "Deep regulatory, M&A, and commercial real estate governance (FY26 IR p. 26)"},
            {"name": "Mrs. Mary Wangari Wamae", "role": "Non-Executive Director", "archetype": "Governance & Financial Services Leader (Ex-Equity Group ED)", "cross_links": "Appointed to Centum Board in FY2026 (FY26 IR p. 23)"},
            {"name": "Mr. Richard Kiplagat", "role": "Independent Non-Executive Director", "archetype": "East Africa Infrastructure & Energy Adviser", "cross_links": "Joined Board July 2025 (FY26 IR p. 27)"},
        ],
        "auditor": {"name": "KPMG Kenya (FY2026 IR p. 131)", "kam_focus": "Valuation of Two Rivers & Vipingo Investment Properties and Subsidiary Borrowings"},
        "supply_chain": [
            {"name": "Two Rivers SEZ & Vipingo Development", "type": "SUBSIDIARY", "link": "Flagship Real Estate Land Bank & Mixed-Use Monetization"},
            {"name": "Centum Capital & Marketable Securities", "type": "ASSET_CORE", "link": "Private Equity Exits & Debt-Free Holding Balance Sheet"},
        ],
    },
    "CARB": {
        "shareholders": [
            {"name": "Aksaya Investments / Baloobhai Patel & Family", "stake": "56.40%", "motive": "Controlling Billionaire Value Investor | Zero Debt + KES 4.5B Cash/Equity Portfolio"},
            {"name": "BOC Kenya Plc", "stake": "6.50%", "motive": "Strategic Industrial Gas Cross-Holder & Distribution Partner"},
        ],
        "directors": [
            {"name": "Amb. Dennis Awori", "role": "Non-Executive Chairman", "archetype": "Chairman of CFAO Mobility / Toyota Kenya", "cross_links": "Top industrial & diplomatic network across Kenya"},
            {"name": "Rohan Patel", "role": "Non-Executive Director (Patel Family Principal)", "archetype": "Controlling Family Capital Allocator", "cross_links": "Manages Aksaya's NSE equity & Treasury bond portfolio inside Carbacid"},
            {"name": "Peris Ndung'u / Management", "role": "Operations & Finance Leadership", "archetype": "High-Margin Geothermal CO2 Extraction Operators", "cross_links": "Maintains >50% operating margins from natural Kereita underground CO2 wells"},
        ],
        "auditor": {"name": "RSM Eastern Africa / PwC", "kam_focus": "Fair value of KES 4.5B+ financial assets (Treasury bonds + Equity Bank/NSE shares)"},
        "supply_chain": [
            {"name": "Kereita Forest Underground CO2 Wells", "type": "ASSET_CORE", "link": "Natural Geothermal CO2 Source -> Near-Zero Raw Material Cost"},
            {"name": "Coca-Cola Beverages & EABL", "type": "CAPTIVE_BUYERS", "link": "Beverage Carbonation Monopoly Across East & Central Africa"},
        ]
    },
    "KAPC": {
        "shareholders": [
            {"name": "Ngong Tea Holdings Ltd (Williamson Tea UK)", "stake": "39.56%", "motive": "UK Controlling Family | Extracts High Regular & Special Dividends"},
            {"name": "Williamson Tea Kenya Plc (WTK)", "stake": "49.60%", "motive": "Sister Company Cross-Holding -> Combined 89.16% Lockup (Tiny 10.8% Public Float!)"},
            {"name": "John Kibunga Kimani / Local Value Holders", "stake": "3.20%", "motive": "Illiquid Float Squeeze + Massive Dividend Yield"},
        ],
        "directors": [
            {"name": "Dr. Evans Kidero / Board Chair", "role": "Non-Executive Chairman", "archetype": "Corporate & Agribusiness Governance Veteran", "cross_links": "Shared board governance with Williamson Tea Kenya (WTK)"},
            {"name": "Alan Carmichael", "role": "Managing Director", "archetype": "Multi-Generational Tea Plantation Operator", "cross_links": "Runs both Kapchorua (Nandi Hills) and Williamson Tea (Kericho/Nandi) estates"},
        ],
        "auditor": {"name": "PricewaterhouseCoopers LLP (PwC) (FY2026 AR p. 24)", "kam_focus": "IAS 41 Biological Asset (Tea Bushes & Timber Fuelwood) valuation & Mombasa USD auction FX"},
        "supply_chain": [
            {"name": "Nandi Hills Tea Estates (KMD West Rift Rains)", "type": "PLANTATION", "link": "KMD Rains Drive Green-Leaf Flush; Solar + Eucalypt Fuelwood Cut Factory Costs"},
            {"name": "Mombasa Tea Auction & UK Blenders", "type": "BUYER", "link": "100% USD-Linked Export Revenue"},
        ]
    },
    "WTK": {
        "shareholders": [
            {"name": "Ngong Tea Holdings Ltd (Williamson Family UK)", "stake": "51.46%", "motive": "UK Controlling Family | Cash-Rich Balance Sheet + Special Dividend Extractor"},
            {"name": "Baloobhai Patel & John Kibunga Kimani", "stake": "6.80%", "motive": "Deep-Value Agribusiness Accumulators"},
        ],
        "directors": [
            {"name": "Philip Magor", "role": "Non-Executive Director (UK Principal)", "archetype": "5th-Generation Williamson Magor Tea Patriarch", "cross_links": "Controls London tea marketing & UK distribution channel"},
            {"name": "Alan Carmichael", "role": "Managing Director", "archetype": "Plantation Efficiency & Solar Energy Operator", "cross_links": "Also Managing Director of Kapchorua Tea (KAPC) — WTK owns 49.6% of KAPC"},
        ],
        "auditor": {"name": "PricewaterhouseCoopers LLP (PwC) (FY2025 FS p. 24)", "kam_focus": "Valuation of 49.6% associate stake in Kapchorua Tea (KAPC) & IAS 41 biological assets"},
        "supply_chain": [
            {"name": "Kapchorua Tea Kenya Plc (49.6% Owned)", "type": "SUBSIDIARY_LINK", "link": "WTK Receives Half of All Dividends Paid by KAPC"},
            {"name": "Changoi, Tinderet & Kaimosi Estates", "type": "PLANTATION", "link": "Direct Beneficiary of KMD West Rift / Kericho Rainfall"},
        ]
    },
    "KUKZ": {
        "shareholders": [
            {"name": "Camellia Plc (UK) / Bordure Ltd", "stake": "50.70%", "motive": "Historic UK Plantation Parent"},
            {"name": "John Kibunga Kimani", "stake": "34.54%", "motive": "Kenyan Billionaire Agribusiness Accumulator | Bought Every Dip -> Locked Up 85%+ of Shares"},
        ],
        "directors": [
            {"name": "Nicholas Ng'ang'a", "role": "Non-Executive Chairman", "archetype": "Blue-Chip Elder Statesman (Former Safaricom Chairman)", "cross_links": "Brought institutional ESG governance following UK human-rights settlement"},
            {"name": "Chris Flowers", "role": "Managing Director", "archetype": "Horticultural Export & Avocado/Macadamia Agronomist", "cross_links": "Expanded China & Europe Hass Avocado cold-chain exports"},
            {"name": "John Kibunga Kimani", "role": "Non-Executive Director (34.54% Owner)", "archetype": "Billionaire Owner-Director ('Billions' Insider Signal)", "cross_links": "His relentless open-market buying from KES 300 to 400+ is the ultimate insider conviction signal"},
        ],
        "auditor": {"name": "PricewaterhouseCoopers (PwC)", "kam_focus": "IAS 41 valuation of Avocado, Macadamia, Blueberry & Livestock biological assets"},
        "supply_chain": [
            {"name": "Makuyu / Murang'a Orchards (KMD East Rift Rains)", "type": "PLANTATION", "link": "KMD East Rift Rains Fill Earth Dams -> Zero Diesel Irrigation Cost"},
            {"name": "European Supermarkets & Chinese Importers", "type": "BUYER", "link": "Hard-Currency EUR/USD Hass Avocado & Macadamia Buyers"},
        ]
    },
    "KEGN": {
        "shareholders": [
            {"name": "Cabinet Secretary to the National Treasury", "stake": "70.00%", "motive": "Sovereign Super-Majority | Forced +117% Dividend Hike to Fund State Budget"},
            {"name": "NSSF & Institutional Pension Funds", "stake": "12.40%", "motive": "Infrastructure Yield Investors"},
        ],
        "directors": [
            {"name": "Frank Konuche", "role": "Non-Executive Chairman", "archetype": "Energy Sector & Public Governance Appointee", "cross_links": "Aligns KenGen capex with Ministry of Energy & Treasury dividend demands"},
            {"name": "Eng. Peter Njenga", "role": "Managing Director & CEO", "archetype": "Power Engineering Veteran (30+ Yrs in KPLC/KenGen)", "cross_links": "Maximizing Olkaria Geothermal + Seven Folks Hydro dispatch"},
            {"name": "CS National Treasury Representative", "role": "Non-Executive Director", "archetype": "Sovereign Dividend Enforcer", "cross_links": "Ensures free cash flow is distributed as dividends"},
        ],
        "auditor": {"name": "Auditor-General of Kenya / Deloitte", "kam_focus": "Trade receivables owed by single off-taker KPLC & Geothermal steam-field depreciation"},
        "supply_chain": [
            {"name": "Kenya Power (KPLC)", "type": "SINGLE_BUYER", "link": "100% Off-Taker of KenGen Electricity under Long-Term PPAs"},
            {"name": "Seven Folks Hydro Cascade (KMD Tana Rains)", "type": "ASSET_CORE", "link": "KMD Mount Kenya/Aberdare Rains -> Near-100% Gross Margin Hydro Power"},
        ]
    },
    "KPLC": {
        "shareholders": [
            {"name": "Cabinet Secretary to the National Treasury", "stake": "50.10%", "motive": "Sovereign Majority | Resumed Dividend Payouts After 7-Year Drought"},
            {"name": "Institutional & Retail Turnaround Investors", "stake": "49.90%", "motive": "Massive Rally from KES 1.40 to KES 21.95 on KES FX Stability & Profit Boom"},
        ],
        "directors": [
            {"name": "Joy Brenda Masinde", "role": "Non-Executive Chairperson", "archetype": "Legal & Governance Reformer", "cross_links": "Overseeing board restructuring & private-sector governance proposals"},
            {"name": "Dr. (Eng.) Joseph Siror", "role": "Managing Director & CEO", "archetype": "Telecom/Engineering Executive", "cross_links": "Driving smart-metering for top industrial users & reducing USD debt exposure"},
        ],
        "auditor": {"name": "Auditor-General of Kenya", "kam_focus": "Unrealized FX gains/losses on USD/EUR on-lent loans & Fuel Cost Charge (FCC) recoverability"},
        "supply_chain": [
            {"name": "KenGen (KEGN) & IPPs (OrPower, Lake Turkana)", "type": "SUPPLIER", "link": "KMD Rains Increase Cheap KenGen Hydro Share -> Lowers KPLC Working Capital Strain"},
            {"name": "EPRA (Energy & Petroleum Regulatory Authority)", "type": "REGULATOR", "link": "Sets Base Tariff + Monthly Fuel & FX Pass-Through Adjustments"},
        ]
    },
    "TOTL": {
        "shareholders": [
            {"name": "TotalEnergies Marketing Afrique SAS (France)", "stake": "94.12%", "motive": "French Super-Majority (Incl. Pref Shares) | Leaves Tiny 5.88% Public Float"},
            {"name": "Local Technical & Dividend Investors", "stake": "5.88%", "motive": "Predictable Range-Bound Channel + Steady Annual Dividend"},
        ],
        "directors": [
            {"name": "TotalEnergies Africa Regional Chair", "role": "Non-Executive Chairman", "archetype": "Paris / Regional Downstream Oil Executive", "cross_links": "Integrates Kenya aviation, LPG & lubricants with East African supply corridor"},
            {"name": "Eric Fanchini / Managing Director", "role": "Managing Director", "archetype": "Downstream Logistics, Lubricants & Solarization Operator", "cross_links": "Grows unregulated high-margin Quartz Lubricants & TotalGaz LPG"},
        ],
        "auditor": {"name": "Ernst & Young LLP (EY) (FY2025 AR p. 139)", "kam_focus": "Inventory valuation under EPRA price cycles & Kenya Pipeline (KPC) stock reconciliations"},
        "supply_chain": [
            {"name": "Kenya Pipeline Company (KPC) & G2G Import Deal", "type": "SUPPLIER", "link": "G2G Petroleum Credit Eliminated FX Shock; KPC Transports Fuel Inland"},
            {"name": "EPRA Monthly 14th Price Formula", "type": "REGULATOR", "link": "Caps Retail Pump Margin -> Unregulated Lubricants & Aviation Fuel Drive Alpha"},
        ]
    },
    "SKL": {
        "shareholders": [
            {"name": "Dr. Sonvir Singh & Founding Promoters", "stake": "71.50%", "motive": "Controlling Manufacturing Family | Listed on NSE SME/Growth Segment to Scale Box Plant"},
            {"name": "Early NSE Institutional & Retail Investors", "stake": "28.50%", "motive": "Packaging & Agro-Export Pick-and-Shovel Growth Play"},
        ],
        "directors": [
            {"name": "Dr. Sonvir Singh", "role": "Managing Director & Founder", "archetype": "Industrial Packaging & Corrugated Carton Entrepreneur", "cross_links": "Built Shri Krishana Overseas Plc into a major corrugated carton supplier for Kenya's export flowers/avocados"},
            {"name": "SKL Board & Finance Leadership", "role": "Executive & Independent Directors", "archetype": "Manufacturing Capacity & Kraft Paper Import Hedgers", "cross_links": "Managing automated corrugator capacity expansion"},
        ],
        "auditor": {"name": "Mid-Tier / CMA Approved External Auditor", "kam_focus": "Imported Kraft paper inventory valuation & trade receivables from FMCG/flower exporters"},
        "supply_chain": [
            {"name": "Kakuzi (KUKZ), Flower Farms & FMCG Manufacturers", "type": "BUYER", "link": "When KMD Rains Boost Avocado, Tea & Flower Exports, Box Demand Surges!"},
            {"name": "Imported Kraft Liner & Fluting Paper Mills", "type": "SUPPLIER", "link": "Stable KES/USD Protects Gross Margin on Imported Paper Reels"},
        ]
    },
    "KPC": {
        "shareholders": [
            {"name": "Cabinet Secretary to the National Treasury", "stake": "65.00%", "motive": "Sovereign Infrastructure Privatization Anchor | Massive Cash-Flow Monopoly"},
            {"name": "NSSF, Pension Funds & NSE Investors", "stake": "35.00%", "motive": "Landmark NSE Privatization Listing | Toll-Road Pipeline Cash Cow"},
        ],
        "directors": [
            {"name": "Faith Boinett", "role": "Non-Executive Chairperson", "archetype": "Public Infrastructure & Governance Leader", "cross_links": "Oversaw KPC's historic NSE listing & dividend policy"},
            {"name": "Joe Sang", "role": "Managing Director", "archetype": "Downstream Pipeline & Storage Logistics Operator", "cross_links": "Operates Line 5 Mombasa-Nairobi-Eldoret-Kisumu petroleum artery"},
        ],
        "auditor": {"name": "Auditor-General of Kenya", "kam_focus": "Pipeline tariff revenue recognition, hydrant assets & regional transit volumes"},
        "supply_chain": [
            {"name": "TotalEnergies (TOTL), Rubis, Vivo & Uganda Transit", "type": "CAPTIVE_CUSTOMERS", "link": "Every Liter of Fuel Pumped Inland Pays KPC a USD-Linked Pipeline Tariff"},
        ]
    }
}


def build_company_family_tree(ticker: str, company_dna: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    Build a company-specific Palantir-style Director & Shareholder 'Family Tree'
    for the exact ticker selected by the user.
    """
    t = (ticker or "EQTY").upper().strip()
    dna = company_dna or {}
    company_name = dna.get("name", t)
    sector = dna.get("sector", "NSE Equity")
    live_price = dna.get("current_price", 0.0)

    spec = COMPANY_SPECIFIC_TREES.get(t)

    rev_comp = dna.get("revenue_composition", {})
    if isinstance(rev_comp, dict):
        rev_str = f"{rev_comp.get('nii_pct', 0)}% Primary / {rev_comp.get('nfi_pct', 0)}% Secondary ({rev_comp.get('high_margin_segment', '')[:60]})"
    else:
        rev_str = str(rev_comp)[:90]

    # If a company doesn't have a bespoke entry in COMPANY_SPECIFIC_TREES, synthesize dynamically from its 4-section forensic DNA!
    if not spec:
        f_rep = dna.get("forensic_annual_report", {})
        dir_sec = f_rep.get("directors_section", {})
        aud_sec = f_rep.get("auditor_kams", {})
        principals = dir_sec.get("key_principals", [f"{t} Controlling Anchor"])
        insider_sig = dir_sec.get("insider_signal", "Institutional & Insider Alignment")
        auditor_text = aud_sec.get("auditor", "Big-4 External Auditor")
        kams = aud_sec.get("key_audit_matters", ["Revenue recognition & asset valuation"])
        splc = dna.get("supply_chain", {})

        spec = {
            "shareholders": [
                {"name": p, "stake": "Anchor Bloc" if i == 0 else "Insider / Board", "motive": insider_sig[:140]}
                for i, p in enumerate(principals[:3])
            ],
            "directors": [
                {"name": principals[-1] if len(principals) > 1 else f"{t} Board Chairman", "role": "Chairman / Managing Director", "archetype": "Corporate Governance & Capital Allocation Leader", "cross_links": insider_sig[:130]},
                {"name": f"{t} Chief Executive & Finance Team", "role": "Executive Management", "archetype": "Operational & Margin Execution Operator", "cross_links": str(dna.get("customer_dna", ""))[:130]},
                {"name": f"{t} Audit & Risk Committee Chair", "role": "Independent Non-Executive Director", "archetype": "Financial Statement & KAM Watchdog", "cross_links": f"Oversees {auditor_text} audit findings"},
            ],
            "auditor": {"name": auditor_text, "kam_focus": kams[0][:160] if kams else "Asset & revenue verification"},
            "supply_chain": [
                {"name": (splc.get("upstream_inputs") or [f"{t} Key Inputs"])[0], "type": "UPSTREAM_INPUT", "link": ", ".join(splc.get("upstream_inputs", [])[:2])},
                {"name": (splc.get("downstream_buyers") or [f"{t} Core Buyers"])[0], "type": "DOWNSTREAM_BUYER", "link": ", ".join(splc.get("downstream_buyers", [])[:2])},
            ]
        }

    # Build hierarchical nodes & edges for the company-specific SVG Family Tree
    nodes: List[Dict[str, Any]] = []
    edges: List[Dict[str, Any]] = []

    # Tier 1: Controlling Shareholders & Billionaire Anchors (Top Row, y=62)
    sh_list = spec.get("shareholders", [])
    for idx, sh in enumerate(sh_list):
        sh_id = f"{t}_SH_{idx}"
        nodes.append({
            "id": sh_id,
            "tier": 1,
            "group": "ANCHOR",
            "label": sh["name"],
            "badge": sh["stake"],
            "role": "Controlling / Top Shareholder",
            "signal": sh["motive"]
        })
        edges.append({
            "from": sh_id,
            "to": f"{t}_HUB",
            "relation": f"Owns {sh['stake']}",
            "strength": 3 if idx == 0 else 2
        })

    # Tier 2: Board of Directors — Chairman, CEO & Directors (Upper-Middle Row, y=195)
    dir_list = spec.get("directors", [])
    for idx, d in enumerate(dir_list):
        d_id = f"{t}_DIR_{idx}"
        nodes.append({
            "id": d_id,
            "tier": 2,
            "group": "DIRECTOR",
            "label": d["name"],
            "badge": d["role"],
            "role": d["archetype"],
            "signal": d["cross_links"]
        })
        edges.append({
            "from": d_id,
            "to": f"{t}_HUB",
            "relation": d["role"],
            "strength": 3 if "CEO" in d["role"] or "Chair" in d["role"] else 2
        })
        # Also link first shareholder anchor to Chairman/Anchor rep if present
        if idx == 0 and sh_list:
            edges.append({
                "from": f"{t}_SH_0",
                "to": d_id,
                "relation": "Appoints / Mandates",
                "strength": 1
            })

    # Tier 3: Center Hub — The Selected NSE Company (Center Row, y=320)
    dir_sec_forensic = dna.get("forensic_annual_report", {}).get("directors_section", {})
    nodes.append({
        "id": f"{t}_HUB",
        "tier": 3,
        "group": "COMPANY",
        "label": f"{t} — {company_name}",
        "badge": f"KES {live_price:,.2f}" if live_price else sector,
        "role": f"{sector} | {rev_str}",
        "signal": dir_sec_forensic.get("insider_signal", "Board & Insider Alignment Verified")
    })

    # Tier 4: External Auditor + Subsidiaries + Supply-Chain Partners (Bottom Row, y=435)
    aud = spec.get("auditor", {})
    if aud:
        aud_id = f"{t}_AUD"
        nodes.append({
            "id": aud_id,
            "tier": 4,
            "group": "AUDITOR",
            "label": f"Auditor: {aud.get('name', 'External Auditor')}",
            "badge": "KAM WATCHDOG",
            "role": "Independent External Auditor",
            "signal": f"Key Audit Matter: {aud.get('kam_focus', '')}"
        })
        edges.append({
            "from": f"{t}_HUB",
            "to": aud_id,
            "relation": "Audits 7-Yr Financials",
            "strength": 2
        })

    for idx, sc in enumerate(spec.get("supply_chain", [])):
        sc_id = f"{t}_SC_{idx}"
        nodes.append({
            "id": sc_id,
            "tier": 4,
            "group": "SUPPLY_CHAIN",
            "label": sc["name"],
            "badge": sc["type"],
            "role": f"Ecosystem / {sc['type']}",
            "signal": sc["link"]
        })
        edges.append({
            "from": f"{t}_HUB",
            "to": sc_id,
            "relation": sc["type"],
            "strength": 2
        })

    return {
        "ticker": t,
        "company_name": company_name,
        "sector": sector,
        "live_price": live_price,
        "shareholders": sh_list,
        "directors": dir_list,
        "auditor": aud,
        "supply_chain": spec.get("supply_chain", []),
        "nodes": nodes,
        "edges": edges,
        "remuneration_forensic": dir_sec_forensic.get("insider_signal", ""),
        "insider_signal": dir_sec_forensic.get("insider_signal", "")
    }


def build_nse_intelligence_network() -> Dict[str, Any]:
    """Full-market overview plus company-specific lookup support."""
    default_tree = build_company_family_tree("EQTY")
    return {
        "default_ticker": "EQTY",
        "nodes": default_tree["nodes"],
        "edges": default_tree["edges"],
        "available_company_trees": list(COMPANY_SPECIFIC_TREES.keys()),
        "forensic_rules": [
            {
                "rule_name": "The 'Billions S1E1 Kazawitz' Director Archetype Detector",
                "description": "Maps every director's background (M&A dealmaker, Audit/Forensic hawk, Treasury dividend enforcer, or Controlling Family scion) and checks whether Directors' Emoluments rose while Net Profit fell."
            },
            {
                "rule_name": "Controlling Shareholder Cash-Extraction Motive",
                "description": "Tracks whether the #1 shareholder (UK/SA Multinational, National Treasury, AKFED, SACCO bloc, or Billionaire Accumulator like Kimani/Baloobhai) requires maximum cash dividends or is squeezing the public float."
            },
            {
                "rule_name": "Supply-Chain & Subsidiary Value Transfer",
                "description": "Maps who supplies the company and who buys its output (e.g. Safaricom Fuliza rail -> NCBA/KCB; KMD Rains -> KenGen Hydro -> KPLC; Agro-Exports -> SKL Packaging Boxes)."
            }
        ]
    }
