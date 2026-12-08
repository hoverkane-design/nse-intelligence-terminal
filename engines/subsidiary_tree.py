#!/usr/bin/env python3
"""
Corporate Group & Subsidiary Profit-Contribution Tree Engine (`subsidiary_tree.py`)
==================================================================================
Maps holding-company structures across East Africa for NSE-listed groups:
  - KCB Group (Kenya, TMB DRC, BPR Rwanda, Tanzania, Uganda, South Sudan, Burundi, NBK exit)
  - Equity Group (Kenya, EquityBCDC DRC, Uganda, Tanzania, Rwanda, South Sudan, Finserve, Life)
  - Safaricom (Kenya M-PESA/Telco, Safaricom Ethiopia, M-PESA Africa)
  - EABL (KBL Kenya, UBL Uganda, Serengeti Breweries Tanzania, UDV Kenya)
  - NCBA Group (Kenya, Tanzania, Uganda, Rwanda, Leasing, Investment Bank, Insurance)
  - Co-operative Bank (Co-op Kenya, Kingdom Bank, South Sudan, Bancassurance, Co-op Trust)
  - I&M Group (Kenya, Rwanda, Tanzania, Uganda, Bank One Mauritius)
  - DTB / DTK (Kenya, Tanzania, Uganda, Burundi)
  - Britam (Life Kenya, General Kenya, Asset Mgmt, Uganda, Tanzania, Rwanda, Malawi/Moz)
  - Sasini (Tea Estates, Coffee Mills, Macadamia & Avocado Export Division, Retail)
  - Centum (Two Rivers, Vipingo, Centum RE, Nabo Capital, Longhorn, Zohari)
  - Jubilee, NMG, Stanbic (SBIC), Liberty (LBTY), and automatic fallback for single-entity counters.

Powers:
  1. Interactive Plotly Hierarchical Subsidiary Tree (Group Hub -> Regional/Operating Subs)
  2. Subsidiary Profit Contribution Waterfall / Breakdown Table
  3. Natural-Language Analyst Q&A (e.g., "KCB Tanzania how much money did the sub make?")
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional


SUBSIDIARY_VAULT: Dict[str, List[Dict[str, Any]]] = {
    "KCB": [
        {
            "name": "KCB Bank Kenya",
            "country": "Kenya",
            "ownership_pct": 100.0,
            "sector_role": "Core Domestic Commercial Bank (Largest Profit Engine)",
            "revenue_kes_b": 116.4,
            "pat_kes_b": 41.2,
            "yoy_pat_pct": 18.5,
            "status": "ACTIVE",
            "analyst_note": "Drives ~67% of Group profit; recovering rapidly as legacy corporate NPL provisioning peaks.",
        },
        {
            "name": "Trust Merchant Bank (TMB)",
            "country": "DR Congo",
            "ownership_pct": 85.0,
            "sector_role": "USD-Dominated DRC Banking Subsidiary",
            "revenue_kes_b": 38.6,
            "pat_kes_b": 11.4,
            "yoy_pat_pct": 24.0,
            "status": "ACTIVE",
            "analyst_note": "Crown-jewel regional acquisition; generates ~18.5% of Group PAT in hard currency (USD).",
        },
        {
            "name": "BPR Bank Rwanda",
            "country": "Rwanda",
            "ownership_pct": 87.7,
            "sector_role": "2nd Largest Commercial Bank in Rwanda",
            "revenue_kes_b": 13.8,
            "pat_kes_b": 3.85,
            "yoy_pat_pct": 16.0,
            "status": "ACTIVE",
            "analyst_note": "Strong ROE (>20%) and low NPLs following BPR + KCB Rwanda merger.",
        },
        {
            "name": "KCB Bank Tanzania",
            "country": "Tanzania",
            "ownership_pct": 100.0,
            "sector_role": "Tanzanian Commercial & Trade Finance Subsidiary",
            "revenue_kes_b": 7.9,
            "pat_kes_b": 2.35,
            "yoy_pat_pct": 21.4,
            "status": "ACTIVE",
            "analyst_note": "Steady double-digit growth (~KES 2.35B PAT, ~3.8% of Group profit) driven by Dar es Salaam trade corridor & SME lending.",
        },
        {
            "name": "KCB Bank Uganda",
            "country": "Uganda",
            "ownership_pct": 100.0,
            "sector_role": "Ugandan Commercial & Oil-Corridor Bank",
            "revenue_kes_b": 7.2,
            "pat_kes_b": 1.92,
            "yoy_pat_pct": 19.0,
            "status": "ACTIVE",
            "analyst_note": "Benefiting from Uganda infrastructure & EACOP supply-chain banking fees.",
        },
        {
            "name": "KCB Bank South Sudan",
            "country": "South Sudan",
            "ownership_pct": 100.0,
            "sector_role": "FX & Humanitarian Settlement Bank",
            "revenue_kes_b": 5.4,
            "pat_kes_b": 1.15,
            "yoy_pat_pct": -8.0,
            "status": "ACTIVE",
            "analyst_note": "High nominal margins but exposed to SSP hyperinflation (IAS 29 monetary adjustments).",
        },
        {
            "name": "KCB Bank Burundi",
            "country": "Burundi",
            "ownership_pct": 100.0,
            "sector_role": "Burundi Commercial Banking Arm",
            "revenue_kes_b": 2.1,
            "pat_kes_b": 0.58,
            "yoy_pat_pct": 12.0,
            "status": "ACTIVE",
            "analyst_note": "Small but profitable regional contributor (~1% of Group PAT).",
        },
        {
            "name": "KCB Capital, Bancassurance & Asset Mgmt",
            "country": "Kenya",
            "ownership_pct": 100.0,
            "sector_role": "Non-Bank Investment Banking, Insurance & Wealth",
            "revenue_kes_b": 3.4,
            "pat_kes_b": 1.45,
            "yoy_pat_pct": 22.0,
            "status": "ACTIVE",
            "analyst_note": "Capital-light high-ROE fee business boosting Group NFI.",
        },
        {
            "name": "National Bank of Kenya (NBK)",
            "country": "Kenya",
            "ownership_pct": 100.0,
            "sector_role": "Divested / Sale to Access Bank Plc",
            "revenue_kes_b": 9.8,
            "pat_kes_b": -2.10,
            "yoy_pat_pct": -15.0,
            "status": "DIVESTED",
            "analyst_note": "Historically weighed on Group NPLs and Tier-1 capital; sale to Access Bank frees capital and lifts Group ROE.",
        },
    ],
    "EQTY": [
        {
            "name": "Equity Bank Kenya",
            "country": "Kenya",
            "ownership_pct": 100.0,
            "sector_role": "Flagship Domestic Retail & SME Bank",
            "revenue_kes_b": 92.5,
            "pat_kes_b": 27.8,
            "yoy_pat_pct": 12.0,
            "status": "ACTIVE",
            "analyst_note": "Core KES deposit engine (~53% of Group PAT) with massive agency & mobile banking float.",
        },
        {
            "name": "EquityBCDC (DR Congo)",
            "country": "DR Congo",
            "ownership_pct": 94.3,
            "sector_role": "2nd Largest Bank in DRC (USD Balance Sheet)",
            "revenue_kes_b": 58.2,
            "pat_kes_b": 16.4,
            "yoy_pat_pct": 22.5,
            "status": "ACTIVE",
            "analyst_note": "Powerhouse regional subsidiary generating >30% of Group profit in USD.",
        },
        {
            "name": "Equity Bank Uganda",
            "country": "Uganda",
            "ownership_pct": 100.0,
            "sector_role": "Ugandan Commercial & SME Subsidiary",
            "revenue_kes_b": 14.1,
            "pat_kes_b": 2.9,
            "yoy_pat_pct": 38.0,
            "status": "ACTIVE",
            "analyst_note": "Rebounding sharply after cleaning up 2023-2024 NPL provisions.",
        },
        {
            "name": "Equity Bank Rwanda",
            "country": "Rwanda",
            "ownership_pct": 99.1,
            "sector_role": "Fast-Growing Rwanda Commercial Arm (incl. Cogebanque)",
            "revenue_kes_b": 12.6,
            "pat_kes_b": 3.6,
            "yoy_pat_pct": 28.0,
            "status": "ACTIVE",
            "analyst_note": "Cogebanque acquisition vaulted Equity to top-tier scale in Rwanda.",
        },
        {
            "name": "Equity Bank Tanzania",
            "country": "Tanzania",
            "ownership_pct": 100.0,
            "sector_role": "Tanzania SME & Trade Subsidiary",
            "revenue_kes_b": 6.8,
            "pat_kes_b": 1.45,
            "yoy_pat_pct": 25.0,
            "status": "ACTIVE",
            "analyst_note": "Turned solidly profitable as digital & trade finance scale.",
        },
        {
            "name": "Equity Bank South Sudan",
            "country": "South Sudan",
            "ownership_pct": 100.0,
            "sector_role": "FX & NGO Payments Bank",
            "revenue_kes_b": 3.2,
            "pat_kes_b": 0.45,
            "yoy_pat_pct": -5.0,
            "status": "ACTIVE",
            "analyst_note": "Small subsidiary; earnings subject to IAS 29 hyperinflation adjustments.",
        },
        {
            "name": "Equity Life & General Insurance",
            "country": "Kenya",
            "ownership_pct": 100.0,
            "sector_role": "Fast-Scaling Bancassurance & Life Underwriter",
            "revenue_kes_b": 7.5,
            "pat_kes_b": 1.85,
            "yoy_pat_pct": 42.0,
            "status": "ACTIVE",
            "analyst_note": "Fastest-growing non-banking profit pillar (40%+ ROE).",
        },
    ],
    "SCOM": [
        {
            "name": "Safaricom Kenya (M-PESA, Data & Voice)",
            "country": "Kenya",
            "ownership_pct": 100.0,
            "sector_role": "Dominant Kenyan Telecom & FinTech Cash Machine",
            "revenue_kes_b": 364.0,
            "pat_kes_b": 95.5,
            "yoy_pat_pct": 12.8,
            "status": "ACTIVE",
            "analyst_note": "M-PESA (>42% of service revenue) and Mobile Data fund the entire group dividend.",
        },
        {
            "name": "Safaricom Telecommunications Ethiopia",
            "country": "Ethiopia",
            "ownership_pct": 51.7,
            "sector_role": "Greenfield 4G/M-PESA Telecom Operator",
            "revenue_kes_b": 14.2,
            "pat_kes_b": -28.4,
            "yoy_pat_pct": 31.0,
            "status": "ACTIVE",
            "analyst_note": "Loss-making growth startup hit by Birr FX float, but customer base passed 7M+ and losses are narrowing toward FY27 breakeven.",
        },
        {
            "name": "M-PESA Africa (50% JV with Vodacom)",
            "country": "Pan-Africa",
            "ownership_pct": 50.0,
            "sector_role": "Continental FinTech Platform & IP Hub",
            "revenue_kes_b": 6.8,
            "pat_kes_b": 2.4,
            "yoy_pat_pct": 26.0,
            "status": "ACTIVE",
            "analyst_note": "High-margin FinTech software & remittance joint venture.",
        },
    ],
    "EABL": [
        {
            "name": "Kenya Breweries Ltd (KBL)",
            "country": "Kenya",
            "ownership_pct": 100.0,
            "sector_role": "Core Kenyan Beer & Senator Keg Brewer (Tusker, White Cap)",
            "revenue_kes_b": 76.5,
            "pat_kes_b": 7.4,
            "yoy_pat_pct": 9.5,
            "status": "ACTIVE",
            "analyst_note": "Largest subsidiary (~62% of Group revenue); sensitive to Kenyan excise-tax hikes & KES borrowing rates.",
        },
        {
            "name": "Uganda Breweries Ltd (UBL)",
            "country": "Uganda",
            "ownership_pct": 98.2,
            "sector_role": "Ugandan Beer & Spirits Subsidiary (Bell, Waragi)",
            "revenue_kes_b": 28.4,
            "pat_kes_b": 3.1,
            "yoy_pat_pct": 16.0,
            "status": "ACTIVE",
            "analyst_note": "Strong margin expansion and resilient volume growth in Uganda.",
        },
        {
            "name": "Serengeti Breweries Ltd (SBL)",
            "country": "Tanzania",
            "ownership_pct": 72.5,
            "sector_role": "Tanzanian Brewer (Serengeti Lite, Pilsner)",
            "revenue_kes_b": 19.6,
            "pat_kes_b": 1.35,
            "yoy_pat_pct": 11.2,
            "status": "ACTIVE",
            "analyst_note": "Growing ~16% of EABL revenue with rising local barley sourcing.",
        },
        {
            "name": "UDV Kenya Ltd",
            "country": "Kenya",
            "ownership_pct": 46.3,
            "sector_role": "Premium Spirits Bottler & Distributor (Johnnie Walker, Chrome, Gilbeys)",
            "revenue_kes_b": 14.2,
            "pat_kes_b": 2.05,
            "yoy_pat_pct": 14.0,
            "status": "ACTIVE",
            "analyst_note": "Highest operating margin segment (spirits).",
        },
    ],
    "NCBA": [
        {
            "name": "NCBA Bank Kenya",
            "country": "Kenya",
            "ownership_pct": 100.0,
            "sector_role": "Corporate, Asset Finance & M-Shwari/Fuliza Digital Bank",
            "revenue_kes_b": 51.8,
            "pat_kes_b": 18.4,
            "yoy_pat_pct": 9.0,
            "status": "ACTIVE",
            "analyst_note": "Dominant #1 in Kenya vehicle/machinery asset finance (~38% share) + Fuliza/M-Shwari fees.",
        },
        {
            "name": "NCBA Bank Tanzania",
            "country": "Tanzania",
            "ownership_pct": 92.6,
            "sector_role": "Tanzanian Corporate & Digital Subsidiary",
            "revenue_kes_b": 4.9,
            "pat_kes_b": 1.15,
            "yoy_pat_pct": 34.0,
            "status": "ACTIVE",
            "analyst_note": "Completed post-merger turnaround from losses into solid KES 1B+ profit contributor.",
        },
        {
            "name": "NCBA Bank Uganda",
            "country": "Uganda",
            "ownership_pct": 100.0,
            "sector_role": "Ugandan Commercial & MoKash Digital Lending Bank",
            "revenue_kes_b": 4.4,
            "pat_kes_b": 1.05,
            "yoy_pat_pct": 22.0,
            "status": "ACTIVE",
            "analyst_note": "Strong digital lending growth via MTN MoKash partnership.",
        },
        {
            "name": "NCBA Bank Rwanda",
            "country": "Rwanda",
            "ownership_pct": 100.0,
            "sector_role": "Rwanda Commercial & Digital Subsidiary",
            "revenue_kes_b": 2.8,
            "pat_kes_b": 0.62,
            "yoy_pat_pct": 18.0,
            "status": "ACTIVE",
            "analyst_note": "Lean digital-first subsidiary.",
        },
        {
            "name": "NCBA Insurance (ex-AIG Kenya) & NCBA Investment Bank",
            "country": "Kenya",
            "ownership_pct": 100.0,
            "sector_role": "General Insurance, Wealth Mgmt & Stockbroking",
            "revenue_kes_b": 4.6,
            "pat_kes_b": 1.18,
            "yoy_pat_pct": 29.0,
            "status": "ACTIVE",
            "analyst_note": "100% AIG Kenya buyout strengthens fee/insurance diversification.",
        },
    ],
    "COOP": [
        {
            "name": "Co-operative Bank of Kenya",
            "country": "Kenya",
            "ownership_pct": 100.0,
            "sector_role": "SACCO-Anchored Retail & Corporate Bank",
            "revenue_kes_b": 74.2,
            "pat_kes_b": 24.4,
            "yoy_pat_pct": 10.5,
            "status": "ACTIVE",
            "analyst_note": "Core SACCO deposit moat generates >92% of Group profit.",
        },
        {
            "name": "Kingdom Bank Ltd",
            "country": "Kenya",
            "ownership_pct": 90.0,
            "sector_role": "Turnaround MSME & Asset Finance Subsidiary (ex-Jamii Bora)",
            "revenue_kes_b": 4.6,
            "pat_kes_b": 1.12,
            "yoy_pat_pct": 26.0,
            "status": "ACTIVE",
            "analyst_note": "Textbook turnaround from distress to >KES 1B annual profit.",
        },
        {
            "name": "Co-operative Bank of South Sudan",
            "country": "South Sudan",
            "ownership_pct": 51.0,
            "sector_role": "JV with Government of South Sudan",
            "revenue_kes_b": 2.4,
            "pat_kes_b": 0.38,
            "yoy_pat_pct": 4.0,
            "status": "ACTIVE",
            "analyst_note": "Profitable JV; subject to SSP currency translation.",
        },
        {
            "name": "Co-op Trust Investment & Bancassurance",
            "country": "Kenya",
            "ownership_pct": 100.0,
            "sector_role": "Fund Management & Insurance Intermediary",
            "revenue_kes_b": 2.1,
            "pat_kes_b": 0.85,
            "yoy_pat_pct": 18.0,
            "status": "ACTIVE",
            "analyst_note": "Manages KES 240B+ pension & SACCO funds.",
        },
    ],
    "DTK": [
        {
            "name": "DTB Kenya",
            "country": "Kenya",
            "ownership_pct": 100.0,
            "sector_role": "Core Merchant & Trade-Finance Bank",
            "revenue_kes_b": 28.4,
            "pat_kes_b": 6.45,
            "yoy_pat_pct": 15.0,
            "status": "ACTIVE",
            "analyst_note": "77% NII spread engine anchored by AKFED merchant deposits.",
        },
        {
            "name": "DTB Tanzania",
            "country": "Tanzania",
            "ownership_pct": 66.0,
            "sector_role": "Major Tanzanian Commercial Bank",
            "revenue_kes_b": 10.6,
            "pat_kes_b": 2.48,
            "yoy_pat_pct": 21.0,
            "status": "ACTIVE",
            "analyst_note": "Strong #2 profit pillar (~24% of Group PAT) across Dar es Salaam & Arusha trade hubs.",
        },
        {
            "name": "DTB Uganda",
            "country": "Uganda",
            "ownership_pct": 66.7,
            "sector_role": "Ugandan Commercial & Trade Bank",
            "revenue_kes_b": 5.1,
            "pat_kes_b": 1.12,
            "yoy_pat_pct": 14.0,
            "status": "ACTIVE",
            "analyst_note": "Consistent double-digit regional contributor.",
        },
        {
            "name": "DTB Burundi",
            "country": "Burundi",
            "ownership_pct": 83.7,
            "sector_role": "Burundi Commercial Subsidiary",
            "revenue_kes_b": 1.3,
            "pat_kes_b": 0.35,
            "yoy_pat_pct": 10.0,
            "status": "ACTIVE",
            "analyst_note": "Small profitable niche subsidiary.",
        },
    ],
    "IMH": [
        {
            "name": "I&M Bank Kenya",
            "country": "Kenya",
            "ownership_pct": 100.0,
            "sector_role": "Affluent Corporate & SME Bank",
            "revenue_kes_b": 34.2,
            "pat_kes_b": 10.8,
            "yoy_pat_pct": 16.0,
            "status": "ACTIVE",
            "analyst_note": "Zero-fee digital retail expansion driving deposit growth.",
        },
        {
            "name": "I&M Bank Rwanda",
            "country": "Rwanda",
            "ownership_pct": 54.5,
            "sector_role": "Listed Rwandan Commercial Bank",
            "revenue_kes_b": 6.9,
            "pat_kes_b": 2.15,
            "yoy_pat_pct": 22.0,
            "status": "ACTIVE",
            "analyst_note": "High-ROE regional star.",
        },
        {
            "name": "I&M Bank Tanzania",
            "country": "Tanzania",
            "ownership_pct": 77.8,
            "sector_role": "Tanzanian Corporate & SME Bank",
            "revenue_kes_b": 4.2,
            "pat_kes_b": 0.92,
            "yoy_pat_pct": 28.0,
            "status": "ACTIVE",
            "analyst_note": "Recovering strongly after NPL cleanup.",
        },
        {
            "name": "I&M Bank Uganda",
            "country": "Uganda",
            "ownership_pct": 90.0,
            "sector_role": "Ugandan Commercial Subsidiary (ex-Orient Bank)",
            "revenue_kes_b": 4.8,
            "pat_kes_b": 0.88,
            "yoy_pat_pct": 31.0,
            "status": "ACTIVE",
            "analyst_note": "Scaling corporate & treasury franchise post-acquisition.",
        },
        {
            "name": "Bank One Mauritius (50% JV)",
            "country": "Mauritius",
            "ownership_pct": 50.0,
            "sector_role": "Offshore Private Banking & Regional Trade Hub",
            "revenue_kes_b": 4.5,
            "pat_kes_b": 1.35,
            "yoy_pat_pct": 14.0,
            "status": "ACTIVE",
            "analyst_note": "Hard-currency USD/EUR offshore earnings diversification.",
        },
    ],
    "SASN": [
        {
            "name": "Sasini Tea Estates (Kericho & Nyeri)",
            "country": "Kenya",
            "ownership_pct": 100.0,
            "sector_role": "CTC & Orthodox Tea Production & Factories",
            "revenue_kes_b": 3.45,
            "pat_kes_b": 0.14,
            "yoy_pat_pct": -45.0,
            "status": "ACTIVE",
            "analyst_note": "Core volume division (~52% of revenue); compressed by Mombasa Tea Auction oversupply & higher estate wages.",
        },
        {
            "name": "Sasini Coffee Mills & Kiambu Estates",
            "country": "Kenya",
            "ownership_pct": 100.0,
            "sector_role": "Specialty Arabica Coffee Growing, Milling & Export",
            "revenue_kes_b": 1.15,
            "pat_kes_b": 0.11,
            "yoy_pat_pct": 12.0,
            "status": "ACTIVE",
            "analyst_note": "Supported by firm global Arabica prices, offset partially by KES strength.",
        },
        {
            "name": "Sasini Macadamia & Hass Avocado Export Division",
            "country": "Kenya",
            "ownership_pct": 100.0,
            "sector_role": "EPZ Nut Processing & Fresh Avocado Exports (EU/ME/Asia)",
            "revenue_kes_b": 1.82,
            "pat_kes_b": -0.05,
            "yoy_pat_pct": -115.0,
            "status": "ACTIVE",
            "analyst_note": "Hit hardest in FY24 by global macadamia glut, Red Sea freight surcharges, and capex working-capital interest — primary recovery lever for FY25-26.",
        },
        {
            "name": "Savannah Coffee Lounge & Local Retail",
            "country": "Kenya",
            "ownership_pct": 100.0,
            "sector_role": "Branded Domestic Coffee & Tea Value-Add",
            "revenue_kes_b": 0.18,
            "pat_kes_b": 0.04,
            "yoy_pat_pct": 8.0,
            "status": "ACTIVE",
            "analyst_note": "Small stable KES cash-flow retail arm.",
        },
    ],
    "CTUM": [
        {
            "name": "Two Rivers Development & SEZ",
            "country": "Kenya",
            "ownership_pct": 58.3,
            "sector_role": "Mixed-Use Mall, Office & Special Economic Zone Land",
            "revenue_kes_b": 4.9,
            "pat_kes_b": 0.95,
            "yoy_pat_pct": 140.0,
            "status": "ACTIVE",
            "analyst_note": "SEZ land sales & debt restructuring flipped Two Rivers from heavy drag to value unlock.",
        },
        {
            "name": "Vipingo Development (Kilifi)",
            "country": "Kenya",
            "ownership_pct": 100.0,
            "sector_role": "10,254-Acre Coastal Residential & Industrial Park",
            "revenue_kes_b": 3.8,
            "pat_kes_b": 1.15,
            "yoy_pat_pct": 32.0,
            "status": "ACTIVE",
            "analyst_note": "High-margin coastal residential & industrial land monetization.",
        },
        {
            "name": "Nabo Capital & Marketable Securities",
            "country": "Kenya",
            "ownership_pct": 100.0,
            "sector_role": "Asset Management & Treasury Bond Portfolio",
            "revenue_kes_b": 2.9,
            "pat_kes_b": 1.10,
            "yoy_pat_pct": 24.0,
            "status": "ACTIVE",
            "analyst_note": "Cash-generative treasury & fund-management arm.",
        },
        {
            "name": "Longhorn Publishers (LKL)",
            "country": "Kenya / Regional",
            "ownership_pct": 60.2,
            "sector_role": "Listed Educational Publishing Subsidiary",
            "revenue_kes_b": 1.6,
            "pat_kes_b": -0.18,
            "yoy_pat_pct": -12.0,
            "status": "ACTIVE",
            "analyst_note": "Small drag due to curriculum transition & GoK textbook payment delays.",
        },
    ],
    "BRIT": [
        {
            "name": "Britam Life Assurance Kenya",
            "country": "Kenya",
            "ownership_pct": 100.0,
            "sector_role": "Kenya's #1 Life & Pension Insurer",
            "revenue_kes_b": 21.4,
            "pat_kes_b": 3.45,
            "yoy_pat_pct": 21.0,
            "status": "ACTIVE",
            "analyst_note": "Primary profit driver via massive long-duration Kenya Treasury Bond float.",
        },
        {
            "name": "Britam General Insurance Kenya",
            "country": "Kenya",
            "ownership_pct": 100.0,
            "sector_role": "Motor, Medical & Property Underwriter",
            "revenue_kes_b": 11.8,
            "pat_kes_b": 0.42,
            "yoy_pat_pct": 14.0,
            "status": "ACTIVE",
            "analyst_note": "Thin margins due to 11%+ medical claims inflation.",
        },
        {
            "name": "Britam Asset Managers",
            "country": "Kenya",
            "ownership_pct": 100.0,
            "sector_role": "Unit Trusts & Wealth Management (MMF Leader)",
            "revenue_kes_b": 3.9,
            "pat_kes_b": 1.15,
            "yoy_pat_pct": 28.0,
            "status": "ACTIVE",
            "analyst_note": "High-ROE capital-light fee engine.",
        },
        {
            "name": "Britam Regional (UG, TZ, RW, SS, MW, MZ)",
            "country": "Regional (6 Countries)",
            "ownership_pct": 100.0,
            "sector_role": "East & Southern Africa General/Micro-Insurance",
            "revenue_kes_b": 8.6,
            "pat_kes_b": 0.82,
            "yoy_pat_pct": 19.0,
            "status": "ACTIVE",
            "analyst_note": "Growing regional diversification contributing ~15% of Group PAT.",
        },
    ],
}


def get_subsidiary_tree(ticker: str, company: Dict[str, Any]) -> Dict[str, Any]:
    """Return hierarchical Group -> Subsidiary tree + profit share metrics for `ticker`."""
    sym = ticker.strip().upper()
    name = company.get("name", sym)
    a = company.get("audited_7yr", {})
    grp_rev = float(a.get("revenue_kes_b", [0.0])[-1])
    grp_pat = float(a.get("net_profit_kes_b", [0.0])[-1])

    subs = SUBSIDIARY_VAULT.get(sym)
    if not subs:
        # Clean single-entity / segment fallback derived from revenue_composition
        rc = company.get("revenue_composition", {})
        p1 = float(rc.get("nii_pct", 65.0)) / 100.0
        p2 = max(0.0, 1.0 - p1)
        subs = [
            {
                "name": rc.get("high_margin_segment", f"{name} Core Operations")[:48],
                "country": "Kenya",
                "ownership_pct": 100.0,
                "sector_role": "Primary Operating Division / Segment",
                "revenue_kes_b": round(grp_rev * p1, 2),
                "pat_kes_b": round(grp_pat * min(0.80, p1 + 0.08), 2),
                "yoy_pat_pct": 8.0,
                "status": "ACTIVE",
                "analyst_note": "Primary margin engine from company DNA profile.",
            },
            {
                "name": rc.get("high_volume_segment", f"{name} Secondary Segment")[:48],
                "country": "Kenya",
                "ownership_pct": 100.0,
                "sector_role": "Secondary Operating Division / Segment",
                "revenue_kes_b": round(grp_rev * p2, 2),
                "pat_kes_b": round(grp_pat * max(0.20, p2 - 0.08), 2),
                "yoy_pat_pct": 5.0,
                "status": "ACTIVE",
                "analyst_note": "Secondary volume / ancillary revenue stream.",
            },
        ]

    total_pos_pat = sum(max(0.0, float(s["pat_kes_b"])) for s in subs) or 1.0
    total_sub_rev = sum(max(0.0, float(s["revenue_kes_b"])) for s in subs) or 1.0

    enriched_subs = []
    for s in subs:
        item = dict(s)
        pat_b = float(item["pat_kes_b"])
        rev_b = float(item["revenue_kes_b"])
        item["pat_share_pct"] = round((pat_b / total_pos_pat) * 100.0, 1)
        item["rev_share_pct"] = round((rev_b / total_sub_rev) * 100.0, 1)
        item["pat_kes_m"] = round(pat_b * 1000.0, 1)
        enriched_subs.append(item)

    countries = sorted({s["country"] for s in enriched_subs})
    return {
        "ticker": sym,
        "group_name": name,
        "group_revenue_kes_b": round(grp_rev, 2),
        "group_pat_kes_b": round(grp_pat, 2),
        "subsidiary_count": len(enriched_subs),
        "countries": countries,
        "has_multi_country": len(countries) > 1,
        "subsidiaries": enriched_subs,
    }


def match_subsidiary_in_question(
    ticker: str,
    question: str,
    company: Dict[str, Any],
) -> Optional[Dict[str, Any]]:
    """
    Detect if the user's question explicitly asks about a specific subsidiary or regional unit
    (e.g., "KCB Tanzania how much money did the sub make?", "TMB DRC", "Safaricom Ethiopia",
    "Serengeti Breweries", "Kingdom Bank", "NBK", "Show all subsidiaries").
    Uses strict word boundaries and never hijacks financial/sector checklist questions.
    """
    q = (question or "").strip().lower()
    if not q:
        return None

    # Never hijack explicit financial/sector KPI checklist queries (e.g., RWA, Government Securities,
    # IRA Solvency, Installed Capacity, M-PESA ARPU, Net Asset Value, Investment Properties, Going Concern)
    if re.search(
        r"\b(capital\s*adequacy|core\s*capital|rwa|risk[\-\s]weighted|government\s*securities|solvency|"
        r"combined\s*ratio|biological\s*assets?|installed\s*capacity|system\s*loss|arpu|occupancy|"
        r"net\s*asset\s*value|\bnav\b|investment\s*propert|going\s*concern|cost[\-\s]to[\-\s]income|"
        r"casa|stage\s*[123]|receivables?\s*ageing|contingent\s*liabilit)\b",
        q,
    ) and not re.search(r"\b(subsidiar|how\s+much\s+(?:money\s+)?did\s+(?:the\s+)?sub)\b", q):
        return None

    tree = get_subsidiary_tree(ticker, company)
    subs = tree["subsidiaries"]

    # Check if user asked generally for ALL subsidiaries / group structure
    if re.search(r"\b(all\s+subsidiar|show\s+subsidiar|subsidiaries|group\s+structure|entities|breakdown\s+by\s+country)\b", q):
        # Still check if they named a specific country/unit below; otherwise return full tree
        want_all = True
    else:
        want_all = False

    best_match: Optional[Dict[str, Any]] = None
    best_score = 0

    aliases = {
        "tanzania": [r"\btanzania\b", r"\bdar\s+es\s+salaam\b", r"\bserengeti\b", r"\bsbl\b"],
        "uganda": [r"\buganda\b", r"\bubl\b", r"\bkampala\b", r"\bmonitor\s+publications?\b"],
        "rwanda": [r"\brwanda\b", r"\bbpr\b", r"\bkigali\b"],
        "dr congo": [r"\bcongo\b", r"\bdrc\b", r"\btmb\b", r"\bbcdc\b", r"\bequitybcdc\b", r"\bkinshasa\b"],
        "ethiopia": [r"\bethiopia\b", r"\baddis\b"],
        "south sudan": [r"\bsouth\s+sudan\b", r"\bjuba\b"],
        "burundi": [r"\bburundi\b"],
        "mauritius": [r"\bmauritius\b", r"\bbank\s+one\b"],
    }

    generic = {
        "bank", "group", "ltd", "limited", "plc", "kenya", "kcb", "equity", "ncba", "dtb", "i&m",
        "britam", "sasini", "absa", "jubilee", "centum", "safaricom", "kengen", "kplc", "unga",
        "securities", "investment", "investments", "asset", "assets", "management", "capital",
        "holdings", "insurance", "general", "life", "health", "property", "properties", "land",
        "real", "estate", "africa", "east", "power", "energy", "cement", "geothermal", "hydro",
        "thermal", "wind", "services", "operations", "division", "solutions", "commercial",
        "corporate", "retail", "business", "financial", "trust", "fund", "funds", "core",
        "manufacturing", "milling", "animal", "human", "nutrition", "hotels", "lodges",
        "media", "print", "digital", "broadcast", "nation", "standard", "m-pesa", "two", "rivers",
    }

    has_sub_intent = bool(re.search(r"\b(subsidiar|sub\b|unit|branch|how\s+much\s+did|profit\s+did|make|made)\b", q))

    for s in subs:
        score = 0
        s_name = s["name"].lower()
        s_country = s["country"].lower()

        # Check strict word-boundary country aliases
        for c_key, pats in aliases.items():
            if c_key in s_country and any(re.search(p, q) for p in pats):
                score += 6

        # Exact distinct subsidiary name phrase match (e.g. "kingdom bank", "national bank", "serengeti breweries")
        clean_sname = re.sub(r"\([^)]*\)", "", s_name).strip()
        if len(clean_sname) >= 6 and clean_sname in q:
            score += 7

        # Distinct non-generic token match ONLY when user shows subsidiary intent or exact acronym
        for tok in re.findall(r"[a-z0-9&\-]{3,}", s_name):
            if tok in generic:
                continue
            if re.search(rf"\b{re.escape(tok)}\b", q):
                score += 5 if has_sub_intent else 3

        # Special Kenya standalone check if user specifically asks "Kenya sub" or "Kenya bank"
        if "kenya" in s_country and any(p in q for p in ["kenya sub", "kenya bank", "domestic sub", "kbl", "nbk"]):
            if ("nbk" in q and "national bank" in s_name) or ("kbl" in q and "kenya breweries" in s_name) or ("nbk" not in q and "kbl" not in q and "kenya" in s_name):
                score += 5

        if score > best_score:
            best_score = score
            best_match = s

    if best_match is not None and best_score >= 5:
        return {"tree": tree, "matched_sub": best_match}

    if want_all or re.search(r"\b(subsidiar|regional\s+subs|breakdown\s+by\s+country)\b", q):
        return {"tree": tree, "matched_sub": None}

    return None
