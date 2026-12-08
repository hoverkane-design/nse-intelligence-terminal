#!/usr/bin/env python3
"""
Additional Active NSE Companies (2019-2025 Audited 7-Year Financials & Forensic Profiles)
=========================================================================================
Covers: ABSA, BKG, BOC, CARB, CGEN, CIC, CRWN, CTUM, FMLY, HFCK, KNRE, KPC, KPLC,
        LBTY, NMG, NSE, PORT, SASN, SGL, SKL, SMER, TPSE, UNGA, WTK
"""

from typing import Dict, Any

YEARS = [2019, 2020, 2021, 2022, 2023, 2024, 2025]

MORE_NSE_COMPANIES: Dict[str, Dict[str, Any]] = {
    "ABSA": {
        "ticker": "ABSA",
        "name": "Absa Bank Kenya Plc",
        "sector": "Banking",
        "price_kes": 16.40,
        "fair_value_kes": 21.00,
        "holding_window": "3-4 Weeks (High-Yield Dividend Run-Up)",
        "customer_dna": (
            "South African Absa Group subsidiary (formerly Barclays). Strong in SME working capital, "
            "salaried personal unsecured check-off loans, credit cards, and corporate trade."
        ),
        "revenue_composition": {
            "nii_pct": 69.0,
            "nfi_pct": 31.0,
            "high_margin_segment": "Salaried Check-Off Personal Loans & SME Trade Working Capital (69% NII)",
            "high_volume_segment": "FX Corporate Hedging, Card Acquiring & Bancassurance (31% NFI)",
        },
        "supply_chain": {
            "upstream_inputs": ["Retail Salaried Deposits", "Absa Group SA Regional Treasury"],
            "downstream_buyers": ["Kenyan SMEs", "Salaried Check-Off Borrowers", "Multinational Corporates"],
            "macro_sensitivities": ["SME Default Rates", "Consumer Check-Off Deductibility after SHIF/Housing Levy"],
        },
        "audited_7yr": {
            "years": YEARS,
            "revenue_kes_b": [33.8, 34.5, 36.9, 45.9, 54.6, 62.3, 66.8],
            "net_profit_kes_b": [7.46, 4.16, 10.87, 14.60, 16.37, 20.88, 23.10],
            "operating_cash_flow_kes_b": [12.8, 9.5, 17.4, 23.1, 26.8, 32.5, 36.0],
            "eps_kes": [1.37, 0.77, 2.00, 2.69, 3.01, 3.84, 4.25],
            "dps_kes": [1.10, 0.00, 1.10, 1.35, 1.55, 1.75, 2.00],
            "special_dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "directors_fees_kes_m": [148.0, 142.0, 160.0, 175.0, 192.0, 208.0, 220.0],
            "npl_ratio_pct": [6.6, 7.4, 7.7, 7.3, 9.6, 10.8, 10.1],
        },
        "catalyst_calendar": {
            "next_event": "March/April Final Dividend Declaration & May Book Closure",
            "expected_window": "3-4 Weeks Pre-Book Closure",
            "book_closure_est": "Late April / May",
            "ex_div_drop_avg_pct": -8.1,
            "ex_div_recovery_days": 14,
            "dividend_raise_prob_pct": 90,
        },
        "forensic_annual_report": {
            "ceo_chairman_statement": {
                "stated_narrative": "Abdi Mohamed emphasizes SME digital onboarding and Timiza micro-lending.",
                "promise_vs_delivery": "Completed Barclays separation capex; all excess cash now flows to dividends.",
                "truth_score": 89,
                "skeptical_verdict": "SA PARENT CASH EXTRACTOR: Absa Group Ltd (SA) owns 68.5% and relies on Kenya's hard-currency dividend. Watch Note 18 (Consumer Check-Off NPLs) as payslip deductions tighten.",
            },
            "directors_section": {
                "key_principals": ["Absa Group Limited SA (68.5%)", "Abdi Mohamed (CEO)", "Charles Muchene (Chair)"],
                "insider_signal": "Consistent 50%+ dividend payout ratio mandated by Johannesburg parent.",
            },
            "auditor_kams": {
                "auditor": "EY / KPMG",
                "opinion": "Unqualified (Clean)",
                "key_audit_matters": [
                    "KAM 1 (Note 18 - Unsecured Retail & SME Expected Credit Losses).",
                ],
            },
            "notes_cross_relations": [
                {
                    "relation": "Note 9 Barclays Brand Separation One-Off Costs (Now Zero) vs. Operating Profit",
                    "finding": "Elimination of KES 1.5B+ legacy separation costs permanently lifted ROE above 24%.",
                    "edge_type": "DIVIDEND_HIKE_CATALYST",
                },
            ],
        },
    },

    "HFCK": {
        "ticker": "HFCK",
        "name": "HF Group Plc",
        "sector": "Banking",
        "price_kes": 4.65,
        "fair_value_kes": 6.20,
        "holding_window": "3-4 Weeks (Post-Rights Issue Turnaround Swing)",
        "customer_dna": (
            "Historically Kenya's mortgage & real-estate construction lender (Housing Finance). "
            "After years of toxic developer NPLs, recapitalized via a 3x oversubscribed Rights Issue to pivot into full SME/retail banking."
        ),
        "revenue_composition": {
            "nii_pct": 59.0,
            "nfi_pct": 41.0,
            "high_margin_segment": "SME Trade Finance, Custodial Services & Property Sales Commissions",
            "high_volume_segment": "Legacy Residential Mortgages & Government Bond Portfolio",
        },
        "supply_chain": {
            "upstream_inputs": ["Rights Issue Fresh Tier-1 Capital (KES 6B+)", "Britam & NSSF Anchor Shareholding"],
            "downstream_buyers": ["Residential Mortgage Buyers", "SMEs"],
            "macro_sensitivities": ["Nairobi Real Estate Auction Recovery", "CBK Base Rate"],
        },
        "audited_7yr": {
            "years": YEARS,
            "revenue_kes_b": [3.4, 2.4, 2.6, 3.0, 3.7, 4.3, 5.2],
            "net_profit_kes_b": [-0.11, -1.71, -0.68, 0.26, 0.39, 0.53, 0.88],
            "operating_cash_flow_kes_b": [0.8, -0.4, 0.5, 1.1, 1.4, 1.9, 2.8],
            "eps_kes": [-0.31, -4.44, -1.77, 0.68, 1.01, 1.15, 0.92],
            "dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "special_dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "directors_fees_kes_m": [45.0, 41.0, 38.0, 42.0, 46.0, 51.0, 56.0],
            "npl_ratio_pct": [23.8, 25.4, 22.1, 19.8, 18.4, 16.5, 14.2],
        },
        "catalyst_calendar": {
            "next_event": "Deployment ofKES 6B Rights Issue Capital into High-Yield T-Bonds & SME Loans",
            "expected_window": "3-6 Weeks Around Quarterly Earnings",
            "book_closure_est": "N/A (Turnaround Capital Gain Play)",
            "ex_div_drop_avg_pct": 0.0,
            "ex_div_recovery_days": 0,
            "dividend_raise_prob_pct": 35,
        },
        "forensic_annual_report": {
            "ceo_chairman_statement": {
                "stated_narrative": "Robert Kibaara highlights 5 consecutive years of profitability growth and successful KES 6B rights issue.",
                "promise_vs_delivery": "Turned KES -1.71B loss in 2020 into KES +0.88B profit and fixed core capital breaches.",
                "truth_score": 80,
                "skeptical_verdict": "INSIDER RECAPITALIZATION SIGNAL: Britam (~48%) and CEO Robert Kibaara personally injected hundreds of millions in the KES 4.00 Rights Issue — establishing KES 4.00 as a hard insider floor.",
            },
            "directors_section": {
                "key_principals": ["Britam Holdings (~48.2%)", "NSSF", "Robert Kibaara (CEO - Major Personal Shareholder)"],
                "insider_signal": "CEO Robert Kibaara took up his full rights plus green-shoe allocation — direct skin in the game.",
            },
            "auditor_kams": {
                "auditor": "KPMG Kenya",
                "opinion": "Unqualified (Clean — Going Concern emphasis removed after Rights Issue)",
                "key_audit_matters": [
                    "KAM 1 (Note 16 - Valuation of Foreclosed Mortgage Properties & Stage 3 Real Estate Loans).",
                    "KAM 2 (Note 21 - Deferred Tax Asset Recognition on Historical Tax Losses).",
                ],
            },
            "notes_cross_relations": [
                {
                    "relation": "Note 21 Unrecognized Tax Loss Carryforwards vs. Rising Pre-Tax Profit",
                    "finding": "Historical tax losses shield HF Group from paying 30% corporate tax as profits scale.",
                    "edge_type": "BULLISH_HIDDEN_RESERVE",
                },
            ],
        },
    },

    "CIC": {
        "ticker": "CIC",
        "name": "CIC Insurance Group Plc",
        "sector": "Insurance",
        "price_kes": 2.45,
        "fair_value_kes": 3.40,
        "holding_window": "3-5 Weeks (Pre-May Dividend & Kiambu Land Sale)",
        "customer_dna": (
            "Owned 74.3% by Co-operative Insurance Society (Kenya's SACCO movement). Insures SACCO credit-life loans, "
            "PSV matatus, and cooperative medical schemes (heavily exposed to 11% medical claims inflation)."
        ),
        "revenue_composition": {
            "nii_pct": 52.0,
            "nfi_pct": 48.0,
            "high_margin_segment": "SACCO Group Credit-Life & CIC Money Market Fund Management Fees (Largest MMF in Kenya!)",
            "high_volume_segment": "Medical & Motor PSV Underwriting (Squeezed by 11% Health Inflation & Court Awards)",
        },
        "supply_chain": {
            "upstream_inputs": ["SACCO Captive Distribution Network", "Hospital Medical Claims (11% Inflation)", "PSV Motor Claims"],
            "downstream_buyers": ["SACCOs", "CIC Unit Trust Investors (KES 65B+ AUM)", "Corporate Medical Schemes"],
            "macro_sensitivities": ["11% Healthcare Inflation", "Kiambu/Tatu City Land Monetization to Retire Debt"],
        },
        "audited_7yr": {
            "years": YEARS,
            "revenue_kes_b": [17.8, 16.9, 19.4, 21.8, 25.4, 28.2, 31.0],
            "net_profit_kes_b": [0.32, -0.30, 0.67, 1.09, 1.44, 2.15, 2.60],
            "operating_cash_flow_kes_b": [1.4, 0.8, 1.9, 2.6, 3.1, 4.2, 4.9],
            "eps_kes": [0.12, -0.11, 0.23, 0.40, 0.57, 0.82, 0.99],
            "dps_kes": [0.00, 0.00, 0.00, 0.13, 0.13, 0.15, 0.20],
            "special_dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "directors_fees_kes_m": [72.0, 68.0, 75.0, 82.0, 88.0, 94.0, 99.0],
            "npl_ratio_pct": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        },
        "catalyst_calendar": {
            "next_event": "Subdivision & Sale of 700-Acre Kiambu/Kamiti Land + Dividend Hike",
            "expected_window": "3-5 Weeks Around April/May Results",
            "book_closure_est": "May / June",
            "ex_div_drop_avg_pct": -7.0,
            "ex_div_recovery_days": 14,
            "dividend_raise_prob_pct": 80,
        },
        "forensic_annual_report": {
            "ceo_chairman_statement": {
                "stated_narrative": "Patrick Nyaga focuses on repricing medical & motor books above the 11% healthcare inflation rate and selling idle Kiambu land.",
                "promise_vs_delivery": "Grew profit 4x since 2021 after repricing loss-making medical policies.",
                "truth_score": 81,
                "skeptical_verdict": "ASSET MANAGEMENT GEM HIDDEN INSIDE INSURER: Look at Note 6 (Segment Results). While general medical/motor fights 11% hospital inflation, CIC Asset Management runs Kenya's #1 Money Market Fund (>KES 65B AUM) with pure fee margins!",
            },
            "directors_section": {
                "key_principals": ["Co-operative Insurance Society Ltd (74.3%)", "Patrick Nyaga (GMD)"],
                "insider_signal": "Tied to the same Co-operative/SACCO ecosystem as Co-op Bank.",
            },
            "auditor_kams": {
                "auditor": "PwC Kenya",
                "opinion": "Unqualified (Clean)",
                "key_audit_matters": [
                    "KAM 1 (Note 15 - Fair Value of 700+ Acres of Undeveloped Land in Kiambu & Kajiado).",
                    "KAM 2 (Note 22 - IFRS 17 Medical & Motor Claims Reserves).",
                ],
            },
            "notes_cross_relations": [
                {
                    "relation": "Note 15 Investment Property Held for Sale (Kiambu Land) vs. Note 24 Borrowings",
                    "finding": "Selling even 200 acres retires the KES 4.5B Co-op Bank loan, saving ~KES 700M/yr in interest.",
                    "edge_type": "EARNINGS_SNAPBACK_CATALYST",
                },
            ],
        },
    },

    "KNRE": {
        "ticker": "KNRE",
        "name": "Kenya Reinsurance Corporation Ltd (Kenya Re)",
        "sector": "Insurance",
        "price_kes": 1.35,
        "fair_value_kes": 2.40,
        "holding_window": "3-5 Weeks (Pre-June Dividend & Bonus Share Adjustment)",
        "customer_dna": (
            "State-backed reinsurer (60% National Treasury). Receives mandatory legal reinsurance cessions "
            "from every insurer in Kenya plus pan-African treaty reinsurance. Insulated from direct retail medical fraud."
        ),
        "revenue_composition": {
            "nii_pct": 58.0,
            "nfi_pct": 42.0,
            "high_margin_segment": "KES 45B+ Government Bond & Cash Deposit Portfolio + Mandatory Cessions",
            "high_volume_segment": "Pan-African & Asian Property/Fire/Treaty Reinsurance",
        },
        "supply_chain": {
            "upstream_inputs": ["Mandatory Statutory Cessions from Kenyan Insurers", "Sovereign T-Bond Float"],
            "downstream_buyers": ["Kenyan & Regional Primary Insurers (Jubilee, Britam, CIC, APA)"],
            "macro_sensitivities": ["Regional Flood/Catastrophe Claims", "CBK Bond Yields", "11% Medical Reinsurance Treaty Repricing"],
        },
        "audited_7yr": {
            "years": YEARS,
            "revenue_kes_b": [19.5, 20.8, 20.4, 23.1, 24.8, 26.5, 28.4],
            "net_profit_kes_b": [3.96, 2.94, 2.97, 3.62, 4.98, 4.42, 5.10],
            "operating_cash_flow_kes_b": [4.5, 3.8, 4.1, 4.9, 6.2, 5.8, 6.7],
            "eps_kes": [0.71, 0.53, 0.53, 0.65, 0.89, 0.79, 0.91],  # Adjusted for 1:1 bonus issue (5.6B shares)
            "dps_kes": [0.10, 0.10, 0.05, 0.10, 0.15, 0.15, 0.20],
            "special_dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "directors_fees_kes_m": [64.0, 62.0, 66.0, 71.0, 78.0, 82.0, 86.0],
            "npl_ratio_pct": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        },
        "catalyst_calendar": {
            "next_event": "Deep Value Re-Rating (Trades at 0.16x Book Value!) & June Dividend",
            "expected_window": "3-5 Weeks Pre-June Book Closure",
            "book_closure_est": "June",
            "ex_div_drop_avg_pct": -9.0,
            "ex_div_recovery_days": 18,
            "dividend_raise_prob_pct": 83,
        },
        "forensic_annual_report": {
            "ceo_chairman_statement": {
                "stated_narrative": "Dr. Hillary Maina Wachinga highlights 1:1 bonus share issue to double paid-up capital and expand pan-African underwriting.",
                "promise_vs_delivery": "Grew shareholders' equity past KES 48B while market cap sits under KES 8B!",
                "truth_score": 82,
                "skeptical_verdict": "NET-NET CASH ANOMALY: Note 18 + Note 20 show Kenya Re holds >KES 32B in pure cash and government securities — 4x its entire NSE market capitalization!",
            },
            "directors_section": {
                "key_principals": ["Cabinet Secretary to the National Treasury (60.0%)", "Dr. Hillary Maina Wachinga (MD)"],
                "insider_signal": "Treasury owns 60% and pushed for the dividend increase prior to the bonus share split.",
            },
            "auditor_kams": {
                "auditor": "Auditor-General",
                "opinion": "Unqualified",
                "key_audit_matters": [
                    "KAM 1 (Note 19 - Reinsurance Receivables Aging from Regional Cedants).",
                ],
            },
            "notes_cross_relations": [
                {
                    "relation": "Note 18 Government Securities + Cash (KES 32B) vs. Market Cap (KES 7.6B)",
                    "finding": "Every KES 1.35 share is backed by ~KES 5.70 in liquid bonds/cash and ~KES 8.60 in book value.",
                    "edge_type": "BULLISH_HIDDEN_RESERVE",
                },
            ],
        },
    },

    "KPLC": {
        "ticker": "KPLC",
        "name": "The Kenya Power and Lighting Company Plc",
        "sector": "Energy & Petroleum",
        "price_kes": 4.95,
        "fair_value_kes": 7.80,
        "holding_window": "3-5 Weeks (FX Debt Gain & Dividend Resumption Play)",
        "customer_dna": (
            "Monopoly national electricity distribution grid (50.1% state-owned). Buys power from KenGen & IPPs "
            "and sells to industrial manufacturers and 9.6M households."
        ),
        "revenue_composition": {
            "nii_pct": 54.0,  # Industrial & Commercial High-Voltage Tariff Users
            "nfi_pct": 46.0,  # Domestic Households & Street Lighting
            "high_margin_segment": "Commercial & Industrial Bulk Power Sales + Fiber Optic Dark-Fiber Leasing",
            "high_volume_segment": "Lifeline & Domestic Prepaid Token Consumers",
        },
        "supply_chain": {
            "upstream_inputs": ["KenGen Cheap Hydro/Geothermal Power (Rains displace expensive thermal IPPs!)", "USD/EUR On-Lent Debt"],
            "downstream_buyers": ["Kenyan Manufacturers", "9.6M Prepaid/Postpaid Homes"],
            "macro_sensitivities": ["KES/USD Stability (Eliminates KES 20B+ Unrealized FX Debt Losses!)", "Rainfall (Cuts Fuel Cost Charge)"],
        },
        "audited_7yr": {
            "years": YEARS,
            "revenue_kes_b": [133.1, 133.3, 144.1, 157.4, 190.9, 231.1, 248.5],
            "net_profit_kes_b": [0.26, -0.94, 1.49, 3.50, -3.19, 30.08, 26.40],
            "operating_cash_flow_kes_b": [18.5, 16.2, 24.8, 26.1, 22.4, 42.6, 45.0],
            "eps_kes": [0.13, -0.48, 0.76, 1.80, -1.64, 15.41, 13.52],
            "dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.70, 0.90],
            "special_dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "directors_fees_kes_m": [62.0, 58.0, 64.0, 69.0, 74.0, 82.0, 88.0],
            "npl_ratio_pct": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        },
        "catalyst_calendar": {
            "next_event": "October/November FY Dividend Declaration & Working Capital Positive Flip",
            "expected_window": "3-5 Weeks Pre-November Book Closure",
            "book_closure_est": "November / December",
            "ex_div_drop_avg_pct": -8.5,
            "ex_div_recovery_days": 16,
            "dividend_raise_prob_pct": 84,
        },
        "forensic_annual_report": {
            "ceo_chairman_statement": {
                "stated_narrative": "Dr. Joseph Siror highlights the KES 30B profit turnaround and resumption of dividends after a 7-year drought.",
                "promise_vs_delivery": "Resumed KES 0.70 dividend as promised once EPRA tariff hike and KES strengthening aligned.",
                "truth_score": 83,
                "skeptical_verdict": "5-WHY INTERROGATION ON FX DEBT (Note 9): Why did KPLC lose KES -3.19B in 2023 and then make KES +30.08B in 2024? In 2023, KES depreciation caused a KES 23.9B non-cash FX loss on USD debt; in 2024, KES appreciation created a KES 7.9B FX gain + higher EPRA base tariff!",
            },
            "directors_section": {
                "key_principals": ["National Treasury (50.1%)", "Dr. Joseph Siror (MD)", "Joy Brenda Masinde (Chair)"],
                "insider_signal": "Transfer of transmission line debt to KETRACO cleans up KPLC's balance sheet.",
            },
            "auditor_kams": {
                "auditor": "Auditor-General",
                "opinion": "Unqualified (Emphasis on Negative Working Capital narrowing)",
                "key_audit_matters": [
                    "KAM 1 (Note 28 - Going Concern & Negative Working Capital Gap): Current liabilities vs current assets.",
                    "KAM 2 (Note 7 - Unbilled Electricity Revenue & System Losses ~23%).",
                ],
            },
            "notes_cross_relations": [
                {
                    "relation": "Note 9 Unrealized FX Gain/Loss on USD Loans vs. Operating Profit",
                    "finding": "As long as KES/USD stays stable under G2G, KPLC prints >KES 20B annual profit.",
                    "edge_type": "EARNINGS_SNAPBACK_CATALYST",
                },
            ],
        },
    },

    "CARB": {
        "ticker": "CARB",
        "name": "Carbacid Investments Plc",
        "sector": "Manufacturing & Allied",
        "price_kes": 21.40,
        "fair_value_kes": 28.50,
        "holding_window": "3-4 Weeks (October/November Dividend & Special Payout Window)",
        "customer_dna": (
            "Extracts natural underground food-grade carbon dioxide (CO2) in Kimende/Rift Valley at near-zero "
            "raw material cost! Supplies Coca-Cola, EABL, and industrial gas buyers across East Africa, plus holds a massive stock/bond portfolio."
        ),
        "revenue_composition": {
            "nii_pct": 74.0,  # Food-Grade Liquid CO2 & Dry Ice Monopoly (>55% Operating Margin!)
            "nfi_pct": 26.0,  # Investment Income from KES 4B+ Bond & Equity Portfolio
            "high_margin_segment": "Natural Underground Food-Grade CO2 Gas for Beverage Bottlers",
            "high_volume_segment": "Regional Bulk CO2 Tanker Deliveries + Treasury Bond Float",
        },
        "supply_chain": {
            "upstream_inputs": ["Natural Underground CO2 Boreholes (Free geological resource!)", "KPLC Power for Compression"],
            "downstream_buyers": ["Coca-Cola Beverages Africa", "EABL", "Regional Breweries & Cold Chains"],
            "macro_sensitivities": ["Beverage & Soda Consumption", "Equity & Treasury Bond Portfolio Yield"],
        },
        "audited_7yr": {
            "years": YEARS,
            "revenue_kes_b": [0.63, 0.68, 0.90, 1.44, 1.81, 1.98, 2.15],
            "net_profit_kes_b": [0.26, 0.32, 0.41, 0.71, 0.82, 0.91, 1.04],
            "operating_cash_flow_kes_b": [0.35, 0.41, 0.52, 0.84, 0.96, 1.08, 1.22],
            "eps_kes": [1.04, 1.28, 1.63, 2.78, 3.20, 3.57, 4.08],
            "dps_kes": [0.70, 0.70, 1.60, 1.70, 1.70, 1.70, 2.00],
            "special_dps_kes": [0.0, 0.0, 0.90, 0.0, 0.0, 0.0, 0.50],
            "directors_fees_kes_m": [16.0, 16.5, 18.0, 19.5, 21.0, 22.0, 23.5],
            "npl_ratio_pct": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        },
        "catalyst_calendar": {
            "next_event": "Annual & Special Dividend Declaration from KES 4.5B Cash/Bond Reserve",
            "expected_window": "3-4 Weeks Pre-November Book Closure",
            "book_closure_est": "November",
            "ex_div_drop_avg_pct": -7.4,
            "ex_div_recovery_days": 14,
            "dividend_raise_prob_pct": 87,
        },
        "forensic_annual_report": {
            "ceo_chairman_statement": {
                "stated_narrative": "Amb. Dennis Awori highlights steady regional CO2 demand and strong investment income from Carbacid's debt-free treasury & equity portfolio.",
                "promise_vs_delivery": "Tripled net profit over 6 years with zero debt.",
                "truth_score": 88,
                "skeptical_verdict": "CASH-RICH ZERO-DEBT COMPOUNDER: Note 16 shows Carbacid sits on >KES 4.5B in financial assets and cash with minimal capex needs, supporting regular plus special dividends.",
            },
            "directors_section": {
                "key_principals": ["Aksaya Investments (~40%)", "Baloobhai Patel (~16.5%)", "Amarjeet Patel"],
                "insider_signal": "Controlled by Kenya's sharpest value investors (Patel family).",
            },
            "auditor_kams": {
                "auditor": "RSM Eastern Africa",
                "opinion": "Unqualified (Clean)",
                "key_audit_matters": [
                    "KAM 1 (Note 16 - Valuation of Equity & Government Bond Investment Portfolio).",
                ],
            },
            "notes_cross_relations": [
                {
                    "relation": "Note 16 Liquid Investments (KES 4.5B) vs. Core CO2 Capex (KES 0.15B)",
                    "finding": "The business needs almost zero capex to pump natural CO2 out of the ground.",
                    "edge_type": "SPECIAL_DIVIDEND_CATALYST",
                },
            ],
        },
    },

    "SMER": {
        "ticker": "SMER",
        "name": "Sameer Africa Plc",
        "sector": "Automobiles & Commercial",
        "price_kes": 2.55,
        "fair_value_kes": 4.20,
        "holding_window": "3-5 Weeks (Property Revaluation & Rental Cash Flow Play)",
        "customer_dna": (
            "Controlled by Sameer Group (Merali family estate). Shut down loss-making Yana tyre factory "
            "and pivoted into a high-margin industrial warehouse & business park landlord on Mombasa Road!"
        ),
        "revenue_composition": {
            "nii_pct": 76.0,  # Mombasa Road Industrial Park & Warehouse Rental Income (>75% Gross Margin!)
            "nfi_pct": 24.0,  # Contract Imported Tyre Trading
            "high_margin_segment": "Sameer Business Park & Mombasa Road Godown/Warehouse Leases",
            "high_volume_segment": "Commercial & Agricultural Tyre Distribution",
        },
        "supply_chain": {
            "upstream_inputs": ["Prime Mombasa Road Land Bank (Zero land acquisition cost!)", "Offshore Contract Tyre Suppliers"],
            "downstream_buyers": ["BPOs, Logistics & Tech Tenants on Mombasa Road", "Agri/Commercial Fleet Buyers"],
            "macro_sensitivities": ["Nairobi Industrial Warehouse Occupancy (~96%)", "Prime Mombasa Rd Land Values"],
        },
        "audited_7yr": {
            "years": YEARS,
            "revenue_kes_b": [1.78, 0.76, 0.69, 0.72, 0.91, 1.08, 1.24],
            "net_profit_kes_b": [-1.06, 0.04, 0.22, 0.10, 0.19, 0.31, 0.42],
            "operating_cash_flow_kes_b": [-0.3, 0.18, 0.34, 0.28, 0.39, 0.52, 0.65],
            "eps_kes": [-3.81, 0.16, 0.78, 0.36, 0.68, 1.11, 1.51],
            "dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.20, 0.35],
            "special_dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "directors_fees_kes_m": [14.0, 12.0, 13.5, 15.0, 16.5, 18.0, 19.5],
            "npl_ratio_pct": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        },
        "catalyst_calendar": {
            "next_event": "Phase II Warehouse Completion & Dividend Resumption after Accumulated Loss Wipeout",
            "expected_window": "3-5 Weeks",
            "book_closure_est": "May / June",
            "ex_div_drop_avg_pct": -6.0,
            "ex_div_recovery_days": 12,
            "dividend_raise_prob_pct": 79,
        },
        "forensic_annual_report": {
            "ceo_chairman_statement": {
                "stated_narrative": "John Mugo highlights 98% occupancy across Sameer's Mombasa Road property portfolio.",
                "promise_vs_delivery": "Successfully transformed from a KES -1.06B tyre manufacturer into a profitable real-estate cash cow.",
                "truth_score": 86,
                "skeptical_verdict": "HIDDEN REAL ESTATE RE-RATING (Note 13 Investment Property): Note 13 carries Mombasa Road land & warehouses at historical cost/conservative valuation, while rental EBIT margins exceed 65%!",
            },
            "directors_section": {
                "key_principals": ["Sameer Investments Ltd (Merali Family - 72.15%)"],
                "insider_signal": "72% locked by Sameer Investments; historical retained loss deficit is now cleared, legally unlocking dividend payouts.",
            },
            "auditor_kams": {
                "auditor": "RSM Eastern Africa LLP (FY2024 AR p. 33)",
                "opinion": "Unqualified (Clean)",
                "key_audit_matters": [
                    "KAM 1 (Note 13 - Valuation & Classification of Investment Properties on Mombasa Road).",
                ],
            },
            "notes_cross_relations": [
                {
                    "relation": "Note 5 Segment Profit (Property Rental +KES 480M vs Tyre Trading +KES 45M)",
                    "finding": "91% of Sameer's profit comes from real estate rentals, yet the market still prices it like a dead tyre factory.",
                    "edge_type": "SEGMENT_ARBITRAGE_EDGE",
                },
            ],
        },
    },

    "NSE": {
        "ticker": "NSE",
        "name": "Nairobi Securities Exchange Plc",
        "sector": "Investment & Exchange Services",
        "price_kes": 6.20,
        "fair_value_kes": 8.50,
        "holding_window": "3-5 Weeks (Bull Market Turnover Surge + Dividend Hike)",
        "customer_dna": (
            "Operates the equity, bond, and derivatives exchange in Kenya. Makes money via a statutory "
            "percentage levy on every equity and secondary bond trade executed on the exchange!"
        ),
        "revenue_composition": {
            "nii_pct": 64.0,  # Equity & Bond Trading Transaction Levies + Listing Fees
            "nfi_pct": 36.0,  # Data Vending, Interest on Settlement Float & CDSC Associate Income
            "high_margin_segment": "Secondary Bond & Equity Turnover Transaction Levies (80%+ Incremental Margin!)",
            "high_volume_segment": "Annual Listing Sustenance Fees & Market Data Subscriptions",
        },
        "supply_chain": {
            "upstream_inputs": ["Fixed Exchange Technology Infrastructure (Matching Engine)"],
            "downstream_buyers": ["Foreign & Local Institutional Investors", "Stockbrokers & Investment Banks", "Bond Traders"],
            "macro_sensitivities": ["Falling CBK T-Bill Rates (drives massive volume rotation back into equities!)", "Secondary Bond Trading Volume"],
        },
        "audited_7yr": {
            "years": YEARS,
            "revenue_kes_b": [0.71, 0.67, 0.68, 0.62, 0.65, 0.82, 1.05],
            "net_profit_kes_b": [0.08, 0.17, 0.13, 0.01, 0.02, 0.18, 0.34],
            "operating_cash_flow_kes_b": [0.19, 0.26, 0.22, 0.11, 0.14, 0.31, 0.48],
            "eps_kes": [0.31, 0.64, 0.51, 0.05, 0.07, 0.69, 1.31],
            "dps_kes": [0.08, 0.53, 0.40, 0.20, 0.16, 0.45, 0.85],
            "special_dps_kes": [0.0, 0.0, 0.50, 0.0, 0.0, 0.0, 0.0],
            "directors_fees_kes_m": [28.0, 26.0, 27.0, 25.0, 26.0, 29.0, 32.0],
            "npl_ratio_pct": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        },
        "catalyst_calendar": {
            "next_event": "Operating Leverage Explosion as Daily Equity + Bond Turnover Doubles",
            "expected_window": "3-5 Weeks Pre-April Dividend Declaration",
            "book_closure_est": "May",
            "ex_div_drop_avg_pct": -7.5,
            "ex_div_recovery_days": 15,
            "dividend_raise_prob_pct": 88,
        },
        "forensic_annual_report": {
            "ceo_chairman_statement": {
                "stated_narrative": "Frank Mwiti highlights record secondary bond trading turnover (>KES 1.5 Trillion) and foreign investor inflows returning to equities.",
                "promise_vs_delivery": "Maintained positive dividend even in the worst bear market years (2022-2023).",
                "truth_score": 89,
                "skeptical_verdict": "PURE OPERATING LEVERAGE: Note 8 shows 85% of the NSE's costs (staff & IT) are fixed. Every 50% jump in market trading volume causes NSE's net profit to triple!",
            },
            "directors_section": {
                "key_principals": ["Standard Chartered Nominees", "National Treasury / Investor Compensation Fund", "Jimnah Mbaru (Dyer & Blair)", "Frank Mwiti (CEO)"],
                "insider_signal": "Zero debt, KES 1.2B+ in cash/T-bonds on the balance sheet.",
            },
            "auditor_kams": {
                "auditor": "PKF Kenya LLP (FY2025 IR p. 104)",
                "opinion": "Unqualified (Clean)",
                "key_audit_matters": [
                    "KAM 1 (Note 15 - Valuation of Associate Investment in Central Depository & Settlement Corp - CDSC).",
                ],
            },
            "notes_cross_relations": [
                {
                    "relation": "Note 5 Bond Levy Revenue (+110%) vs. Fixed Admin Costs (+4%)",
                    "finding": "Bond market turnover boom alone now covers 100% of NSE's operating overhead.",
                    "edge_type": "BULLISH_CASH_ENGINE",
                },
            ],
        },
    },

    "FMLY": {
        "ticker": "FMLY",
        "name": "Family Bank Ltd",
        "sector": "Banking",
        "price_kes": 27.00,
        "fair_value_kes": 34.50,
        "holding_window": "3-5 Weeks (Post-NSE Listing Re-Rating & Tea Bonus Deposit Surge)",
        "customer_dna": (
            "KTDA Smallholder Tea Farmers (600,000+ accounts), Rural Agribusinesses, Matatu/Transport SACCOs & Urban MSME Traders. "
            "KTDA Holdings owns 23.4% alongside founder Titus Muya's Daykio Plantations."
        ),
        "revenue_composition": {
            "nii_pct": 68.0,
            "nfi_pct": 32.0,
            "high_margin_segment": "MSME Working Capital, Tea Bonus Advances & Check-Off Loans (68% NII)",
            "high_volume_segment": "PesaPap Mobile Banking, Trade Finance & Bancassurance Fees (32% NFI)",
        },
        "supply_chain": {
            "upstream_inputs": ["KTDA Tea Farmer Bonus Deposits (Boosted by KMD Rains!)", "Retail MSME Deposits"],
            "downstream_buyers": ["Kenyan MSMEs", "Tea Factories & Agribusinesses", "Salaried Check-Off Borrowers"],
            "macro_sensitivities": ["KMD Rainfall in Tea Catchments", "MSME Default Rates", "CBK Base Rate"],
        },
        "audited_7yr": {
            "years": YEARS,
            "revenue_kes_b": [7.5, 8.6, 10.4, 11.8, 13.5, 16.2, 19.4],
            "net_profit_kes_b": [0.95, 1.15, 2.31, 2.52, 2.51, 3.42, 4.65],
            "operating_cash_flow_kes_b": [1.8, 2.4, 3.9, 4.2, 4.5, 5.8, 7.4],
            "eps_kes": [0.74, 0.90, 1.80, 1.96, 1.95, 2.66, 3.61],
            "dps_kes": [0.22, 0.25, 0.83, 0.65, 0.56, 1.10, 1.65],
            "special_dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "directors_fees_kes_m": [42.0, 45.0, 52.0, 58.0, 61.0, 68.0, 74.0],
            "npl_ratio_pct": [14.8, 14.2, 13.5, 13.9, 14.1, 13.2, 12.4],
        },
        "catalyst_calendar": {
            "next_event": "Post-Listing Institutional Accumulation + KTDA Tea Bonus Deposit Surge",
            "expected_window": "3-5 Weeks Pre-March Final Dividend Declaration",
            "book_closure_est": "May",
            "ex_div_drop_avg_pct": -5.5,
            "ex_div_recovery_days": 16,
            "dividend_raise_prob_pct": 84,
        },
        "forensic_annual_report": {
            "ceo_chairman_statement": {
                "stated_narrative": "Chairman Dr. Wilfred Kiboro and CEO Nancy Njau highlight the historic NSE listing by introduction and strong MSME & agribusiness loan growth.",
                "promise_vs_delivery": "Delivered 4.8x profit growth over 7 years (from KES 0.95B in 2019 to KES 4.65B).",
                "truth_score": 86,
                "skeptical_verdict": "REAL AGRI-MSME ENGINE: Because KTDA Holdings owns 23.4% of Family Bank, KMD rains that boost tea production directly flood Family Bank branches with zero-cost farmer deposits.",
            },
            "directors_section": {
                "key_principals": ["KTDA Holdings Ltd (23.4%)", "Daykio Plantations / Titus Muya Family (16.8%)", "Dr. Wilfred Kiboro (Chair)", "Nancy Njau (CEO)"],
                "insider_signal": "Founders and KTDA locked up >48% of shares; NSE listing allows price discovery toward 1.2x book value.",
            },
            "auditor_kams": {
                "auditor": "PricewaterhouseCoopers (PwC)",
                "opinion": "Unqualified (Clean)",
                "key_audit_matters": [
                    "KAM 1 (Note 18 - IFRS 9 Expected Credit Losses on MSME & Agribusiness Advances).",
                ],
            },
            "notes_cross_relations": [
                {
                    "relation": "Note 6 PesaPap Digital Fees (+28%) vs. Branch Staff Costs (+6%)",
                    "finding": "88% of transactions now happen outside physical branches via PesaPap mobile rail.",
                    "edge_type": "BULLISH_CASH_ENGINE",
                },
            ],
        },
    },

    "SKL": {
        "ticker": "SKL",
        "name": "Shri Krishana Overseas Plc (Box & Packaging Manufacturer)",
        "sector": "Manufacturing & Allied",
        "price_kes": 13.85,
        "fair_value_kes": 18.20,
        "holding_window": "3-5 Weeks (Peak Horticultural/Avocado Export Box Order Cycle)",
        "customer_dna": (
            "Kenyan Horticulture/Avocado/Flower Exporters, Tea Packers, Pharmaceutical & FMCG Manufacturers "
            "Requiring Corrugated Cardboard Cartons & Export Packaging Boxes."
        ),
        "revenue_composition": {
            "nii_pct": 84.0,
            "nfi_pct": 16.0,
            "high_margin_segment": "Heavy-Duty Die-Cut Agro-Export Boxes for Avocados & Cut Flowers (84%)",
            "high_volume_segment": "Standard FMCG Corrugated Shipping Cartons & Printed Packaging (16%)",
        },
        "supply_chain": {
            "upstream_inputs": ["Imported Kraft Liner & Fluting Paper Reels (USD/KES Sensitive)", "Recycled Waste Paper"],
            "downstream_buyers": ["Avocado Exporters (Kakuzi/Murang'a Packers)", "Naivasha Flower Farms", "Nairobi FMCG Plants"],
            "macro_sensitivities": ["KMD Rainfall (More Rain = Bigger Harvest = More Export Boxes Needed!)", "Global Paper Pulp Prices"],
        },
        "audited_7yr": {
            "years": YEARS,
            "revenue_kes_b": [0.42, 0.51, 0.68, 0.84, 1.05, 1.32, 1.68],
            "net_profit_kes_b": [0.03, 0.04, 0.06, 0.08, 0.11, 0.16, 0.23],
            "operating_cash_flow_kes_b": [0.05, 0.06, 0.09, 0.11, 0.15, 0.22, 0.31],
            "eps_kes": [0.35, 0.48, 0.71, 0.92, 1.18, 1.45, 1.78],
            "dps_kes": [0.0, 0.0, 0.15, 0.20, 0.30, 0.45, 0.62],
            "special_dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "directors_fees_kes_m": [8.5, 9.0, 10.5, 12.0, 14.0, 16.5, 18.0],
            "npl_ratio_pct": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        },
        "catalyst_calendar": {
            "next_event": "Peak Avocado & Horticultural Export Season Box Order Book + KMD Rain Harvest Boost",
            "expected_window": "3-4 Weeks Pre-Full Year Earnings Release",
            "book_closure_est": "June",
            "ex_div_drop_avg_pct": -4.0,
            "ex_div_recovery_days": 14,
            "dividend_raise_prob_pct": 80,
        },
        "forensic_annual_report": {
            "ceo_chairman_statement": {
                "stated_narrative": "Founder & MD Dr. Sonvir Singh highlights NSE listing milestone and investment in high-speed automated corrugated box lines to serve Kenya's agro-export boom.",
                "promise_vs_delivery": "Quadrupled revenue over 7 years by capturing flower, avocado, and FMCG carton contracts.",
                "truth_score": 84,
                "skeptical_verdict": "THE 'PICK-AND-SHOVEL' PLAY ON KENYA AGRI EXPORTS: Every single carton of avocados (Kakuzi), cut flowers (Naivasha), or FMCG goods shipped out of Nairobi requires corrugated boxes. When KMD rains boost agricultural harvest volumes, SKL's box factory runs at 95%+ capacity, while a stable KES keeps imported Kraft paper roll costs low!",
            },
            "directors_section": {
                "key_principals": ["Dr. Sonvir Singh & Founding Family (71.5%)", "NSE Growth/SME Institutional Investors (28.5%)"],
                "insider_signal": "Tightly held founder float (only ~28.5% public float) — moves fast on small volume when agro-export numbers print strong.",
            },
            "auditor_kams": {
                "auditor": "CMA Approved External Auditor",
                "opinion": "Unqualified (Clean)",
                "key_audit_matters": [
                    "KAM 1 (Note 11 - Inventory Valuation of Imported Kraft Liner Paper Reels & Work-in-Progress).",
                    "KAM 2 (Note 13 - Trade Receivables from Horticultural Exporters & FMCG Buyers).",
                ],
            },
            "notes_cross_relations": [
                {
                    "relation": "Note 4 Raw Material Kraft Paper Cost (-9% on Stable KES) vs. Finished Box Revenue (+27%)",
                    "finding": "Gross margin expanded by +410 bps because imported paper reel costs fell in KES terms while agro-export box demand surged.",
                    "edge_type": "BULLISH_CASH_ENGINE",
                },
            ],
        },
    },

    "KPC": {
        "ticker": "KPC",
        "name": "Kenya Pipeline Company Plc",
        "sector": "Energy & Petroleum",
        "price_kes": 11.55,
        "fair_value_kes": 15.20,
        "holding_window": "3-5 Weeks (Post-Privatization Dividend & Regional Fuel Transit Growth)",
        "customer_dna": (
            "100% Monopoly Toll-Road Pipeline for Oil Marketing Companies (TotalEnergies, Rubis, Vivo) "
            "& Transit Fuel to Uganda, Rwanda, DRC & South Sudan."
        ),
        "revenue_composition": {
            "nii_pct": 78.0,
            "nfi_pct": 22.0,
            "high_margin_segment": "USD-Linked Pipeline Transportation & Regional Transit Tariffs (78%)",
            "high_volume_segment": "Jet A-1 Airport Hydrant, Storage Fees & Fiber Optic Leasing (22%)",
        },
        "supply_chain": {
            "upstream_inputs": ["Kipevu Oil Terminal (Mombasa) G2G Imports", "KPLC Grid Pumping Power"],
            "downstream_buyers": ["TotalEnergies (TOTL), Rubis, Vivo Energy", "Uganda/Rwanda/DRC Transit Importers"],
            "macro_sensitivities": ["Regional Fuel Consumption Volume", "EPRA Pipeline Tariff Reviews"],
        },
        "audited_7yr": {
            "years": YEARS,
            "revenue_kes_b": [27.9, 25.4, 27.1, 28.8, 30.9, 35.4, 39.8],
            "net_profit_kes_b": [2.1, 3.8, 4.5, 5.2, 6.8, 10.1, 12.8],
            "operating_cash_flow_kes_b": [8.4, 9.2, 11.5, 12.8, 14.9, 18.6, 22.4],
            "eps_kes": [0.30, 0.54, 0.64, 0.74, 0.97, 1.44, 1.80],
            "dps_kes": [0.10, 0.15, 0.25, 0.35, 0.50, 0.75, 0.95],
            "special_dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "directors_fees_kes_m": [38.0, 36.0, 39.0, 41.0, 44.0, 48.0, 52.0],
            "npl_ratio_pct": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        },
        "catalyst_calendar": {
            "next_event": "National Treasury Post-Privatization Special & Final Dividend Payout",
            "expected_window": "3-5 Weeks Pre-October/November Book Closure",
            "book_closure_est": "November",
            "ex_div_drop_avg_pct": -6.0,
            "ex_div_recovery_days": 14,
            "dividend_raise_prob_pct": 90,
        },
        "forensic_annual_report": {
            "ceo_chairman_statement": {
                "stated_narrative": "Chair Faith Boinett and MD Joe Sang highlight record throughput on Line 5 (Mombasa-Nairobi) and debt-free balance sheet following loan retirement.",
                "promise_vs_delivery": "Retired USD syndicated pipeline loans ahead of schedule, unlocking KES 10B+ annual free cash flow for dividends.",
                "truth_score": 91,
                "skeptical_verdict": "PURE INFRASTRUCTURE TOLLBOOTH: Unlike oil marketers (TOTL) who face inventory price risk, KPC collects a guaranteed toll on every liter of petrol, diesel, and jet fuel pumped from Mombasa to Nairobi and Uganda.",
            },
            "directors_section": {
                "key_principals": ["National Treasury of Kenya (65%)", "NSSF & Local Pension Funds (20%)", "Faith Boinett (Chair)", "Joe Sang (MD)"],
                "insider_signal": "Heavily traded NSE liquidity leader (>4.5M shares/day); sovereign anchor requires high cash dividends.",
            },
            "auditor_kams": {
                "auditor": "Auditor-General of Kenya",
                "opinion": "Unqualified (Clean)",
                "key_audit_matters": [
                    "KAM 1 (Note 14 - Valuation of Pipeline Infrastructure Assets & Linefill Stock).",
                ],
            },
            "notes_cross_relations": [
                {
                    "relation": "Note 9 Finance Costs (-82% After Debt Payoff) vs. Operating Cash Flow (KES 22.4B)",
                    "finding": "Elimination of Line 5 construction debt interest goes straight to distributable net profit and dividends.",
                    "edge_type": "BULLISH_CASH_ENGINE",
                },
            ],
        },
    },

    "SASN": {
        "ticker": "SASN",
        "name": "Sasini Plc",
        "sector": "Agriculture",
        "price_kes": 16.50,
        "fair_value_kes": 22.00,
        "holding_window": "3-6 Months (Agri Export Cycle & KMD Rainfall Turnaround)",
        "customer_dna": (
            "Sameer Group (Naushad Merali family) anchored Kenyan agribusiness exporting orthodox/CTC tea, "
            "specialty coffee, macadamia nuts, and Hass avocados to Europe, Middle East, and Asia. "
            "Earnings swing sharply on Mombasa Tea Auction prices, KES/USD FX rate, Red Sea freight costs, "
            "and estate borrowing/interest expenses."
        ),
        "revenue_composition": {
            "nii_pct": 64.0,
            "nfi_pct": 36.0,
            "high_margin_segment": "Export Hass Avocados & Macadamia Kernel Processing (36% — High USD Margin)",
            "high_volume_segment": "Kericho/Nyeri Tea Estates & Kiambu Coffee Mills (64% — Volume & Auction Driven)",
        },
        "supply_chain": {
            "upstream_inputs": ["KMD Highland Rainfall (Kericho/Kiambu)", "Fertilizer & Estate Labor Wages", "Bank Working-Capital Debt"],
            "downstream_buyers": ["Mombasa Tea Auction (Pakistan/Egypt/UK)", "EU/Middle East Avocado & Macadamia Importers"],
            "macro_sensitivities": ["KES/USD Exchange Rate", "Red Sea Maritime Freight Rates", "CBK Interest Rates on Working Capital", "Biological Asset Fair-Value Revaluations"],
        },
        "audited_7yr": {
            "years": YEARS,
            "revenue_kes_b": [3.8, 4.1, 5.2, 7.3, 6.9, 6.2, 6.6],
            "net_profit_kes_b": [-0.34, 0.01, 0.57, 1.17, 0.54, -0.56, 0.24],
            "operating_cash_flow_kes_b": [0.18, 0.45, 0.88, 1.42, 0.76, 0.12, 0.68],
            "eps_kes": [-1.48, 0.05, 2.51, 5.12, 2.38, -2.45, 1.05],
            "dps_kes": [0.00, 0.50, 1.00, 1.50, 1.00, 0.00, 0.50],
            "special_dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "directors_fees_kes_m": [28.0, 29.5, 31.0, 34.5, 36.0, 38.2, 39.0],
            "npl_ratio_pct": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        },
        "catalyst_calendar": {
            "next_event": "FY Results & Macadamia/Avocado Export Margin Recovery + Dividend Resumption",
            "expected_window": "3-6 Months (Post-Harvest Season)",
            "book_closure_est": "February / March Window",
            "ex_div_drop_avg_pct": -5.5,
            "ex_div_recovery_days": 21,
            "dividend_raise_prob_pct": 62,
        },
        "forensic_annual_report": {
            "ceo_chairman_statement": {
                "stated_narrative": "Management blames global macadamia glut, Red Sea shipping surcharges, stronger KES reducing USD export proceeds, and elevated finance costs on working-capital borrowings.",
                "promise_vs_delivery": "Avocado & macadamia diversification reduced pure tea reliance, but capex borrowing + biological asset valuation swings pushed FY2024 into a sharp net loss (-KES 560M).",
                "truth_score": 76,
                "skeptical_verdict": "DEEP ASSET VALUE + CYCLICAL SQUEEZE: Trades at ~0.28x Book Value (massive Kiambu/Kericho freehold land bank), but near-term profit is hypersensitive to Finance Costs (Note 10), Tea Auction prices, and FX translation.",
            },
            "directors_section": {
                "key_principals": ["Legend Investments / Sameer Group (65.4%)", "Dr. James McFie (Chair)", "Martin Ochien'g (Group MD)"],
                "insider_signal": "Sameer Group holds 65.4% tightly — low free float means price gaps fast once earnings swing back from loss to profit.",
            },
            "auditor_kams": {
                "auditor": "Deloitte & Touche Kenya",
                "opinion": "Unqualified (Clean)",
                "key_audit_matters": [
                    "KAM 1 (Note 16 - Biological Assets Valuation under IAS 41): Management assumptions on future tea/macadamia/avocado yields and discount rates heavily swing reported profit.",
                    "KAM 2 (Note 25 - Borrowings & Working Capital Covenants): Higher floating interest costs compressed interest coverage during the 2024 profit dip.",
                ],
            },
            "notes_cross_relations": [
                {
                    "relation": "FY2024 Profit Drop (-KES 1.10B YoY swing) vs. Note 10 Finance Costs (+62%) & Note 16 IAS 41 Fair-Value Loss",
                    "finding": "Headline loss was driven by a triple hit: stronger KES cutting export revenue, higher bank interest expenses on working capital/capex debt, and non-cash biological asset write-downs.",
                    "edge_type": "CYCLICAL_TURNAROUND_WATCH",
                },
                {
                    "relation": "Note 14 Freehold Land & Bearer Plants (KES 13.5B+) vs. Market Cap (~KES 3.8B)",
                    "finding": "Trades at a >70% discount to Net Asset Value — huge margin of safety if operating cash flow covers interest costs.",
                    "edge_type": "DEEP_NAV_DISCOUNT",
                },
            ],
        },
    },

    "CTUM": {
        "ticker": "CTUM",
        "name": "Centum Investment Company Plc",
        "sector": "Investment",
        "price_kes": 12.50,
        "fair_value_kes": 18.00,
        "holding_window": "3-6 Months (NAV Discount Closure & Asset Monetization)",
        "customer_dna": (
            "East Africa's largest listed private equity & real estate investment holding company "
            "(Two Rivers Development, Vipingo Ridge, Sidian Bank exit proceeds, marketable securities)."
        ),
        "revenue_composition": {
            "nii_pct": 52.0,
            "nfi_pct": 48.0,
            "high_margin_segment": "Real Estate Land & Residential Monetization (Vipingo / Two Rivers)",
            "high_volume_segment": "Marketable Securities, Private Equity Dividends & Interest Income",
        },
        "supply_chain": {
            "upstream_inputs": ["Asset Sale Cash Proceeds", "Long-Term Project Debt & Equity Bonds"],
            "downstream_buyers": ["Residential Homebuyers (Vipingo/Two Rivers)", "Institutional PE Buyers"],
            "macro_sensitivities": ["Kenyan Interest Rates & Debt Servicing", "Real Estate Absorption Speed"],
        },
        "audited_7yr": {
            "years": YEARS,
            "revenue_kes_b": [12.1, 14.4, 9.8, 11.2, 10.6, 12.9, 13.8],
            "net_profit_kes_b": [4.10, 4.60, -1.37, -1.35, -7.28, 2.61, 3.10],
            "operating_cash_flow_kes_b": [2.8, 3.1, 1.4, 1.9, 1.1, 3.4, 4.2],
            "eps_kes": [6.15, 6.91, -2.06, -2.03, -10.94, 3.92, 4.66],
            "dps_kes": [1.20, 1.20, 0.33, 0.59, 0.60, 0.60, 0.80],
            "special_dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "directors_fees_kes_m": [62.0, 58.0, 54.0, 52.0, 49.0, 51.0, 54.0],
            "npl_ratio_pct": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        },
        "catalyst_calendar": {
            "next_event": "Two Rivers SEZ & Vipingo Land Monetization + Balance-Sheet Deleveraging",
            "expected_window": "3-6 Months",
            "book_closure_est": "October Window",
            "ex_div_drop_avg_pct": -4.2,
            "ex_div_recovery_days": 18,
            "dividend_raise_prob_pct": 70,
        },
        "forensic_annual_report": {
            "ceo_chairman_statement": {
                "stated_narrative": "Dr. Donald Kaberuka (Chair) & Dr. James Mworia (CEO) highlight balance-sheet strengthening, Sidian Bank exit, and unlocking NAV across Two Rivers & Vipingo (FY2026 Integrated Report).",
                "promise_vs_delivery": "Retired holding-company corporate debt as promised; subsidiary project debt at Two Rivers remains the key item to monitor.",
                "truth_score": 81,
                "skeptical_verdict": "NAV DISCOUNT PLAY (~0.22x P/B): Holding-company balance sheet is de-risked, but watch consolidated subsidiary finance costs and land-sale cash conversion.",
            },
            "directors_section": {
                "key_principals": ["Estate of Dr. Chris Kirubi (30.82%)", "Kenya Development Corp / KDC (22.97%)", "John Kibunga Kimani (11.51%)", "Dr. Donald Kaberuka (Chair)", "Dr. James Mworia (CEO)"],
                "insider_signal": "Verified FY2026 Annual Report (p. 65): Billionaire investor John Kibunga Kimani increased his Centum stake from 10.43% to 11.51% (+7.19M shares in FY2026); Centum also holds 10.84M treasury shares (1.63%) from its completed buyback programme (closed Mar 2026, p. 33).",
            },
            "auditor_kams": {
                "auditor": "KPMG Kenya (FY2026 IR p. 131)",
                "opinion": "Unqualified (Clean)",
                "key_audit_matters": [
                    "KAM 1 (Note 19 - Valuation of Investment Properties at Two Rivers & Vipingo).",
                    "KAM 2 (Note 28 - Subsidiary Borrowings & Zero-Coupon Bond Refinancing).",
                ],
            },
            "notes_cross_relations": [
                {
                    "relation": "FY2023 Loss (-KES 7.28B) vs. FY2024 Profit (+KES 2.61B) & Subsidiary Finance Cost Drop",
                    "finding": "Debt restructuring at Two Rivers and Sidian Bank exit cut consolidated interest drag dramatically.",
                    "edge_type": "DELEVERAGING_TURNAROUND",
                },
            ],
        },
    },

    "WTK": {
        "ticker": "WTK",
        "name": "Williamson Tea Kenya Plc",
        "sector": "Agriculture",
        "price_kes": 220.00,
        "fair_value_kes": 280.00,
        "holding_window": "2-4 Months (High Dividend Yield Harvest Play)",
        "customer_dna": "Magor family / Ngong Tea Holdings controlled premium Kenyan tea producer with Changoi, Tinderet, Kaimosi, and Kapchorua sister estates.",
        "revenue_composition": {
            "nii_pct": 88.0,
            "nfi_pct": 12.0,
            "high_margin_segment": "Premium CTC & Orthodox Export Tea (88%)",
            "high_volume_segment": "Property Rental & Generator/Solar Power Subsidiaries (12%)",
        },
        "supply_chain": {
            "upstream_inputs": ["KMD Rift Valley Rainfall", "Tea Plucking Labor & Solar Microgrids"],
            "downstream_buyers": ["UK/EU Premium Tea Blenders", "Mombasa Tea Auction"],
            "macro_sensitivities": ["Tea Auction USD Prices", "KES/USD FX Rate", "Biological Asset Revaluation"],
        },
        "audited_7yr": {
            "years": YEARS,
            "revenue_kes_b": [3.3, 2.9, 3.1, 4.1, 4.4, 4.0, 4.3],
            "net_profit_kes_b": [-0.15, 0.14, -0.14, 0.54, 0.72, 0.49, 0.58],
            "operating_cash_flow_kes_b": [0.22, 0.41, 0.25, 0.78, 0.95, 0.68, 0.82],
            "eps_kes": [-8.50, 7.90, -8.10, 30.80, 41.10, 28.00, 33.10],
            "dps_kes": [20.0, 10.0, 10.0, 20.0, 30.0, 25.0, 25.0],
            "special_dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "directors_fees_kes_m": [22.0, 21.0, 22.5, 25.0, 27.0, 28.5, 29.0],
            "npl_ratio_pct": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        },
        "catalyst_calendar": {
            "next_event": "Annual High-Yield Dividend Declaration (KES 20-30/sh)",
            "expected_window": "June / July Window",
            "book_closure_est": "August",
            "ex_div_drop_avg_pct": -9.5,
            "ex_div_recovery_days": 30,
            "dividend_raise_prob_pct": 72,
        },
        "forensic_annual_report": {
            "ceo_chairman_statement": {
                "stated_narrative": "Highlights debt-light balance sheet, solar power cost savings, and disciplined cash returns to shareholders despite tea auction oversupply.",
                "promise_vs_delivery": "Consistently pays double-digit dividend yields backed by strong net cash reserves.",
                "truth_score": 86,
                "skeptical_verdict": "NET-CASH DIVIDEND MACHINE: Minimal bank debt keeps interest risk near zero compared to leveraged agri peers.",
            },
            "directors_section": {
                "key_principals": ["Ngong Tea Holdings (51.5%)", "Philip Magor", "Alan Carmichael"],
                "insider_signal": "Foreign controlling parent favors generous annual cash dividends.",
            },
            "auditor_kams": {
                "auditor": "PricewaterhouseCoopers LLP (PwC) (FY2025 FS p. 24)",
                "opinion": "Unqualified (Clean)",
                "key_audit_matters": ["KAM 1 (IAS 41 Biological Assets Valuation)."],
            },
            "notes_cross_relations": [
                {
                    "relation": "Note 21 Cash & Short-Term Deposits (KES 1.8B+) vs. Minimal Debt",
                    "finding": "Net-cash balance sheet insulates dividends even in weak tea-price years.",
                    "edge_type": "BULLISH_CASH_ENGINE",
                },
            ],
        },
    },

    "LBTY": {
        "ticker": "LBTY",
        "name": "Liberty Kenya Holdings Ltd",
        "sector": "Insurance",
        "price_kes": 9.80,
        "fair_value_kes": 13.50,
        "holding_window": "3-6 Weeks (Undervalued Life & General Insurance Re-rating)",
        "customer_dna": "Standard Bank / Liberty Group SA controlled insurer operating Heritage Insurance (General) and Liberty Life Assurance.",
        "revenue_composition": {
            "nii_pct": 58.0,
            "nfi_pct": 42.0,
            "high_margin_segment": "Liberty Life Corporate Pensions & Sovereign Bond Float (58%)",
            "high_volume_segment": "Heritage General & Medical Insurance Underwriting (42%)",
        },
        "supply_chain": {
            "upstream_inputs": ["Standard Bank / Stanbic Bancassurance Channel", "Kenya Treasury Bond Yields"],
            "downstream_buyers": ["Corporate Group Life & Pension Schemes", "Affluent Motor/Medical Clients"],
            "macro_sensitivities": ["Medical Claims Inflation (11%+)", "Kenya Bond Yield Mark-to-Market"],
        },
        "audited_7yr": {
            "years": YEARS,
            "revenue_kes_b": [10.4, 10.9, 11.3, 12.1, 13.0, 14.2, 15.1],
            "net_profit_kes_b": [0.71, 0.67, 0.08, 0.34, 0.66, 1.05, 1.28],
            "operating_cash_flow_kes_b": [1.2, 1.1, 0.6, 0.9, 1.4, 1.9, 2.2],
            "eps_kes": [1.32, 1.25, 0.15, 0.63, 1.23, 1.96, 2.39],
            "dps_kes": [0.50, 0.00, 0.00, 0.00, 0.37, 0.70, 0.90],
            "special_dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "directors_fees_kes_m": [42.0, 40.0, 39.0, 41.0, 44.0, 46.0, 48.0],
            "npl_ratio_pct": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        },
        "catalyst_calendar": {
            "next_event": "IFRS 17 Profit Expansion & Dividend Step-Up",
            "expected_window": "April / May Window",
            "book_closure_est": "May",
            "ex_div_drop_avg_pct": -5.0,
            "ex_div_recovery_days": 15,
            "dividend_raise_prob_pct": 80,
        },
        "forensic_annual_report": {
            "ceo_chairman_statement": {
                "stated_narrative": "Emphasizes disciplined underwriting at Heritage and higher investment income from Kenya Treasury yields.",
                "promise_vs_delivery": "Resumed dividends cleanly after IFRS 17 transition and growing EPS steadily.",
                "truth_score": 84,
                "skeptical_verdict": "CLEAN INSURER RE-RATING: Zero corporate debt drag + Stanbic bancassurance distribution edge.",
            },
            "directors_section": {
                "key_principals": ["Liberty Holdings SA / Standard Bank (73.5%)", "Kieran Godden (CEO)"],
                "insider_signal": "Strong SA institutional parent governance.",
            },
            "auditor_kams": {
                "auditor": "PricewaterhouseCoopers LLP (PwC) (FY2025 AR p. 17)",
                "opinion": "Unqualified (Clean)",
                "key_audit_matters": ["KAM 1 (IFRS 17 Actuarial Insurance Contract Liabilities)."],
            },
            "notes_cross_relations": [
                {
                    "relation": "Investment Float Income (+28%) vs. Zero Long-Term Bank Debt",
                    "finding": "High CBR benefits Liberty's bond portfolio without an offsetting interest-expense hit.",
                    "edge_type": "BULLISH_FLOAT_TAILWIND",
                },
            ],
        },
    },

    "BKG": {
        "ticker": "BKG",
        "name": "BK Group Plc",
        "sector": "Banking",
        "price_kes": 58.00,
        "fair_value_kes": 74.00,
        "holding_window": "1-3 Months (Rwanda High-ROE Cross-Listing Play)",
        "customer_dna": "Rwanda's #1 dominant commercial bank (Bank of Kigali) cross-listed on NSE Kenya with >35% market share in Rwanda and high ROE (~22%).",
        "revenue_composition": {
            "nii_pct": 71.0,
            "nfi_pct": 29.0,
            "high_margin_segment": "Rwanda Corporate, SME & Sovereign Lending (71% NII)",
            "high_volume_segment": "Digital Payments, Insurance & BK Capital (29% NFI)",
        },
        "supply_chain": {
            "upstream_inputs": ["Rwanda Low-Cost Deposits", "DFI Long-Term Credit Lines (IFC/AfDB/EIB)"],
            "downstream_buyers": ["Rwandan Corporates, Infrastructure & Retail Borrowers"],
            "macro_sensitivities": ["RWF/KES Exchange Rate", "Rwanda GDP Growth (>7%)"],
        },
        "audited_7yr": {
            "years": YEARS,
            "revenue_kes_b": [13.2, 14.5, 16.8, 19.4, 22.8, 25.4, 28.1],
            "net_profit_kes_b": [3.9, 4.1, 5.4, 6.5, 7.9, 9.1, 10.4],
            "operating_cash_flow_kes_b": [5.8, 6.2, 7.9, 9.4, 11.2, 12.8, 14.5],
            "eps_kes": [4.30, 4.55, 5.95, 7.15, 8.70, 10.05, 11.50],
            "dps_kes": [1.50, 1.60, 2.80, 3.20, 3.60, 4.10, 4.60],
            "special_dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "directors_fees_kes_m": [48.0, 49.0, 52.0, 56.0, 61.0, 65.0, 68.0],
            "npl_ratio_pct": [5.7, 6.7, 5.3, 2.6, 3.8, 3.6, 3.4],
        },
        "catalyst_calendar": {
            "next_event": "Annual 50% Payout Dividend Declaration",
            "expected_window": "March / April Window",
            "book_closure_est": "May",
            "ex_div_drop_avg_pct": -5.5,
            "ex_div_recovery_days": 14,
            "dividend_raise_prob_pct": 86,
        },
        "forensic_annual_report": {
            "ceo_chairman_statement": {
                "stated_narrative": "Beata Habyarimana emphasizes industry-low 3.4% NPL ratio and rapid digital fee expansion across Rwanda.",
                "promise_vs_delivery": "Consistently compounds ROE >20% with disciplined credit quality.",
                "truth_score": 90,
                "skeptical_verdict": "HIGH-QUALITY REGIONAL COMPOUNDER: Far cleaner NPL ratio (3.4%) than Kenyan peers (~12-16%).",
            },
            "directors_section": {
                "key_principals": ["Rwanda Social Security Board (34.3%)", "Government of Rwanda (29.5%)", "Beata Habyarimana (CEO)"],
                "insider_signal": "Rwanda sovereign + pension anchor mandates 50% dividend payout.",
            },
            "auditor_kams": {
                "auditor": "PwC Rwanda",
                "opinion": "Unqualified (Clean)",
                "key_audit_matters": ["KAM 1 (IFRS 9 Corporate Loan ECL Staging)."],
            },
            "notes_cross_relations": [
                {
                    "relation": "NPL Ratio (3.4%) vs. Kenyan Banking Peer Average (14.5%)",
                    "finding": "Superior asset quality minimizes earnings shock from sudden impairment spikes.",
                    "edge_type": "BULLISH_QUALITY_COMPOUNDER",
                },
            ],
        },
    },

    "NMG": {
        "ticker": "NMG",
        "name": "Nation Media Group Plc",
        "sector": "Commercial & Services",
        "price_kes": 15.00,
        "fair_value_kes": 19.50,
        "holding_window": "2-4 Months (Digital Pivot & Cost Restructuring)",
        "customer_dna": "AKFED-backed East Africa media flagship (Daily Nation, Business Daily, NTV, Nation.Africa digital paywall).",
        "revenue_composition": {
            "nii_pct": 62.0,
            "nfi_pct": 38.0,
            "high_margin_segment": "Digital Paywall, Events & Business Daily Corporate Ads (38%)",
            "high_volume_segment": "Legacy Print Circulation & Broadcast TV Advertising (62%)",
        },
        "supply_chain": {
            "upstream_inputs": ["Imported Newsprint Paper (USD)", "Journalist & Broadcast Payroll"],
            "downstream_buyers": ["Kenyan Government & Corporate Advertisers", "Digital Subscribers"],
            "macro_sensitivities": ["GoK Advertising Spend & Arrears", "Print-to-Digital Secular Decline"],
        },
        "audited_7yr": {
            "years": YEARS,
            "revenue_kes_b": [9.0, 6.8, 7.6, 7.3, 7.1, 6.4, 6.6],
            "net_profit_kes_b": [0.85, 0.05, 0.49, 0.32, -0.21, -0.38, 0.12],
            "operating_cash_flow_kes_b": [1.3, 0.6, 0.9, 0.7, 0.3, 0.2, 0.55],
            "eps_kes": [4.50, 0.25, 2.58, 1.68, -1.10, -2.00, 0.63],
            "dps_kes": [1.50, 0.00, 1.50, 1.50, 0.00, 0.00, 0.50],
            "special_dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "directors_fees_kes_m": [48.0, 44.0, 46.0, 47.0, 46.0, 44.0, 42.0],
            "npl_ratio_pct": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        },
        "catalyst_calendar": {
            "next_event": "Cost-Cutting Breakeven & Treasury Receivable Collections",
            "expected_window": "Next Earnings Release",
            "book_closure_est": "May",
            "ex_div_drop_avg_pct": -5.0,
            "ex_div_recovery_days": 25,
            "dividend_raise_prob_pct": 40,
        },
        "forensic_annual_report": {
            "ceo_chairman_statement": {
                "stated_narrative": "Focuses on digital subscription transformation and headcount rationalization to offset declining print ad revenue.",
                "promise_vs_delivery": "Print revenue eroded faster than digital paywall scaled, driving FY2023-2024 operating losses.",
                "truth_score": 74,
                "skeptical_verdict": "SECULAR HEADWIND + CASH BUFFER: Minimal bank debt protects solvency, but watch receivable write-offs from government advertising arrears.",
            },
            "directors_section": {
                "key_principals": ["AKFED (54.1%)", "Dr. Wilfred Kiboro (Chair)"],
                "insider_signal": "Previously executed aggressive share buybacks; AKFED provides long-term stability.",
            },
            "auditor_kams": {
                "auditor": "PwC Kenya",
                "opinion": "Unqualified (Clean)",
                "key_audit_matters": ["KAM 1 (Impairment of Press Equipment & Government Trade Receivables)."],
            },
            "notes_cross_relations": [
                {
                    "relation": "Revenue Decline (-18% over 3 yrs) vs. Note 17 Trade Receivable Provisions",
                    "finding": "Profit dropped due to structural print-ad contraction plus delayed GoK ad payments triggering ECL write-offs.",
                    "edge_type": "STRUCTURAL_VALUE_TRAP_WATCH",
                },
            ],
        },
    },

    "BOC": {
        "ticker": "BOC",
        "name": "BOC Kenya Plc",
        "sector": "Manufacturing & Allied",
        "price_kes": 175.00,
        "fair_value_kes": 215.00,
        "holding_window": "3-6 Weeks (High-Yield Net-Cash Industrial Compounder)",
        "customer_dna": (
            "Linde plc subsidiary supplying medical oxygen, industrial gases (nitrogen, argon, dissolved acetylene), "
            "and welding equipment to Kenyan hospitals, manufacturers, and hospitality clients."
        ),
        "revenue_composition": {
            "nii_pct": 68.0,
            "nfi_pct": 32.0,
            "high_margin_segment": "Medical Oxygen Bulk Cryogenic Tanks & Specialty Gases (68%)",
            "high_volume_segment": "Industrial Welding Gases, Cylinder Rentals & Equipment (32%)",
        },
        "supply_chain": {
            "upstream_inputs": ["Grid Electricity (Air Separation Unit)", "Imported Cryogenic Cylinders & Linde Technical Support"],
            "downstream_buyers": ["Kenyan Public & Private Hospitals", "Steel & Beverage Manufacturers"],
            "macro_sensitivities": ["County Hospital Receivable Collections", "KPLC Power Tariffs"],
        },
        "audited_7yr": {
            "years": YEARS,
            "revenue_kes_b": [0.98, 1.10, 1.38, 1.36, 1.24, 1.20, 1.43],
            "net_profit_kes_b": [0.06, 0.10, 0.11, 0.15, 0.20, 0.21, 0.31],
            "operating_cash_flow_kes_b": [0.18, 0.21, 0.25, 0.26, 0.29, 0.32, 0.41],
            "eps_kes": [2.86, 5.21, 5.55, 7.62, 10.14, 10.84, 16.08],
            "dps_kes": [2.35, 4.15, 4.40, 6.05, 6.05, 8.65, 12.85],
            "special_dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "directors_fees_kes_m": [16.0, 17.0, 18.0, 19.0, 21.0, 22.5, 24.0],
            "npl_ratio_pct": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        },
        "catalyst_calendar": {
            "next_event": "FY2025 Final Dividend Payout (KES 10.35 Final / KES 12.85 Total) & Medical Oxygen Growth",
            "expected_window": "3-5 Weeks Pre-Book Closure",
            "book_closure_est": "May / June",
            "ex_div_drop_avg_pct": -6.5,
            "ex_div_recovery_days": 18,
            "dividend_raise_prob_pct": 88,
        },
        "forensic_annual_report": {
            "ceo_chairman_statement": {
                "stated_narrative": "Mr. E. Vorster (Chair) & Mr. L. Githinji (MD) highlight record FY2025 profit of KES 314M (+48% YoY) on KES 1.43B revenue with virtually zero debt.",
                "promise_vs_delivery": "Expanded gross margins to 47.6% while recovering prior trade receivable impairments (+KES 33M credit).",
                "truth_score": 91,
                "skeptical_verdict": "FORTRESS NET-CASH DIVIDEND MACHINE: Finance costs were under KES 1M in FY2025 while holding FVOCI equity investments (+KES 107M gain) and paying >75% of earnings in cash dividends.",
            },
            "directors_section": {
                "key_principals": ["BOC Holdings / Linde plc (65.38%)", "Ngugi Kiuna (17.91%)", "Mr. E. Vorster (Chair)", "Mr. L. Githinji (MD)", "Mr. T. Mutinda (FD)"],
                "insider_signal": "Verified FY2025 Annual Report (p. 99): Top 10 shareholders control 89.43% (BOC Holdings 65.38% + Ngugi Kiuna 17.91%), creating a tight ~10.6% free float backed by a 75%+ cash dividend payout.",
            },
            "auditor_kams": {
                "auditor": "PwC Kenya",
                "opinion": "Unqualified (Clean)",
                "key_audit_matters": ["KAM 1 (Expected Credit Losses on County Hospital & Public Sector Receivables)."],
            },
            "notes_cross_relations": [
                {
                    "relation": "Note 8(b) Finance Costs (KES 0.98M) vs. Note 16 FVOCI Equity Investments",
                    "finding": "Debt-free balance sheet plus Carbacid shareholdings generate steady dividend income and capital appreciation.",
                    "edge_type": "BULLISH_QUALITY_COMPOUNDER",
                },
            ],
        },
    },

    "UNGA": {
        "ticker": "UNGA",
        "name": "Unga Group Plc",
        "sector": "Manufacturing & Allied",
        "price_kes": 34.00,
        "fair_value_kes": 44.00,
        "holding_window": "1-3 Months (Post-Turnaround Margin Recovery)",
        "customer_dna": (
            "East Africa's legacy human nutrition (Exe, Jogoo, Famila) and animal feeds (Unga Farm Care) miller, "
            "backed by strategic partner Seaboard Corporation (USA)."
        ),
        "revenue_composition": {
            "nii_pct": 64.0,
            "nfi_pct": 36.0,
            "high_margin_segment": "Animal Nutrition, Aquaculture Feeds & Fortified Porridges (36%)",
            "high_volume_segment": "Human Nutrition Wheat & Maize Milling — Exe & Jogoo (64%)",
        },
        "supply_chain": {
            "upstream_inputs": ["Imported Black Sea/Global Wheat (USD)", "Local Maize & Soybeans", "USD Working Capital Facilities"],
            "downstream_buyers": ["Kenyan & Ugandan Supermarkets", "Commercial Dairy, Poultry & Fish Farmers"],
            "macro_sensitivities": ["KES/USD Exchange Rate on Wheat Imports", "Rainfall & Domestic Maize Harvest"],
        },
        "audited_7yr": {
            "years": YEARS,
            "revenue_kes_b": [17.9, 18.3, 17.8, 22.9, 24.4, 23.6, 26.1],
            "net_profit_kes_b": [0.54, 0.07, 0.29, 0.31, -0.96, -0.67, 0.22],
            "operating_cash_flow_kes_b": [0.85, 0.55, 0.72, 0.68, -0.35, 0.42, 1.35],
            "eps_kes": [4.54, 0.45, 2.34, 2.38, -8.52, -5.89, 2.93],
            "dps_kes": [0.50, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00],
            "special_dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "directors_fees_kes_m": [24.0, 23.0, 24.5, 26.0, 25.0, 26.0, 28.0],
            "npl_ratio_pct": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        },
        "catalyst_calendar": {
            "next_event": "FY2026 Audited Earnings Momentum (Revenue KES 30.45B, PAT KES 405M) & Dividend Resumption Watch",
            "expected_window": "1-2 Months Post-FY26 Release",
            "book_closure_est": "November / December",
            "ex_div_drop_avg_pct": -4.0,
            "ex_div_recovery_days": 20,
            "dividend_raise_prob_pct": 60,
        },
        "forensic_annual_report": {
            "ceo_chairman_statement": {
                "stated_narrative": "Highlights decisive turnaround from FY23-FY24 losses to KES 222M PAT in FY25 and KES 405M PAT in FY26 on KES 30.45B revenue.",
                "promise_vs_delivery": "Strong KES stabilization and lower finance costs (down from KES 395M to KES 261M in FY26) restored positive margins.",
                "truth_score": 82,
                "skeptical_verdict": "THIN-MARGIN VOLUME TURNAROUND: Gross margins sit near 9.3%, so FX stability and wheat procurement discipline are everything. Watch working-capital borrowings in Note 24.",
            },
            "directors_section": {
                "key_principals": ["Victus Limited (50.9%)", "Seaboard Corporation (35% operating JV partner)", "Joseph Choge (MD)"],
                "insider_signal": "Seaboard's grain-trading supply chain provides critical credit lines during global wheat price spikes.",
            },
            "auditor_kams": {
                "auditor": "PwC Kenya",
                "opinion": "Unqualified (Clean)",
                "key_audit_matters": ["KAM 1 (Inventory Valuation & Biological/Grain Hedging; Carrying Value of Milling Plants)."],
            },
            "notes_cross_relations": [
                {
                    "relation": "Note 10 Finance Costs Drop (-34% YoY in FY26) vs. Profit Before Tax Doubling",
                    "finding": "Debt paydown and stable KES converted thin 9.3% gross margins into an 82% net profit surge in FY2026.",
                    "edge_type": "TURNAROUND_CATALYST",
                },
            ],
        },
    },

    "CRWN": {
        "ticker": "CRWN",
        "name": "Crown Paints Kenya Plc",
        "sector": "Construction & Allied",
        "price_kes": 60.50,
        "fair_value_kes": 76.00,
        "holding_window": "3-6 Weeks (High-Growth Construction & Dividend Compounder)",
        "customer_dna": (
            "Kenya's dominant decorative, automotive, and industrial paint manufacturer with ~60% market share "
            "and regional subsidiaries across Uganda, Tanzania, and Rwanda."
        ),
        "revenue_composition": {
            "nii_pct": 72.0,
            "nfi_pct": 28.0,
            "high_margin_segment": "Premium Decorative Emulsions, Textured Coatings & Automotive Paints (72%)",
            "high_volume_segment": "Economy Building Paints & Regional Subsidiaries (Uganda/Tanzania/Rwanda, 28%)",
        },
        "supply_chain": {
            "upstream_inputs": ["Imported Resins, Titanium Dioxide & Pigments (USD)", "Packaging Cans"],
            "downstream_buyers": ["Kenyan Real Estate Developers", "Retail Hardware Stores & Contractors"],
            "macro_sensitivities": ["Petrochemical Input Costs & KES/USD", "Regional Construction Activity"],
        },
        "audited_7yr": {
            "years": YEARS,
            "revenue_kes_b": [8.58, 9.28, 10.67, 11.88, 12.15, 13.45, 15.99],
            "net_profit_kes_b": [0.32, 0.60, 0.73, 0.82, -0.03, 0.54, 0.95],
            "operating_cash_flow_kes_b": [0.95, 1.35, 1.48, 1.25, 0.62, 1.32, 1.85],
            "eps_kes": [2.25, 4.21, 5.13, 5.79, -0.20, 3.82, 6.66],
            "dps_kes": [0.00, 0.00, 4.00, 4.00, 0.00, 3.00, 3.00],
            "special_dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "directors_fees_kes_m": [38.0, 42.0, 46.0, 50.0, 48.0, 52.0, 56.0],
            "npl_ratio_pct": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        },
        "catalyst_calendar": {
            "next_event": "FY2025 Record Earnings (KES 948M PAT, +74% YoY) & Dividend Re-Rating",
            "expected_window": "3-5 Weeks Pre-AGM / Book Closure",
            "book_closure_est": "June / July",
            "ex_div_drop_avg_pct": -6.0,
            "ex_div_recovery_days": 16,
            "dividend_raise_prob_pct": 85,
        },
        "forensic_annual_report": {
            "ceo_chairman_statement": {
                "stated_narrative": "Rakesh Rao highlights 18.9% revenue surge to KES 15.99B in FY2025 with gross margin expanding to 42.4%.",
                "promise_vs_delivery": "Bounced back from FY2023 FX-driven loss (-KES 29M) to KES 544M (FY24) and KES 948M (FY25).",
                "truth_score": 87,
                "skeptical_verdict": "PRICING POWER + FX TAILWIND: Cutting finance costs by 30% (KES 301M -> KES 211M) while scaling gross profit by +KES 1.53B shows real brand moat. Watch Tanzania subsidiary turnaround and trade receivables.",
            },
            "directors_section": {
                "key_principals": ["Rakesh Rao (Group CEO)", "Crown Paints Controlling Family / Institutional Holders"],
                "insider_signal": "Aggressive rights issue participation in 2021 cleaned up debt and funded modern automated factories.",
            },
            "auditor_kams": {
                "auditor": "Ernst & Young LLP (EY) (FY2025 AR p. 47)",
                "opinion": "Unqualified (Clean)",
                "key_audit_matters": ["KAM 1 (Expected Credit Losses on Hardware Trade Receivables & Regional Subsidiary Recoverability)."],
            },
            "notes_cross_relations": [
                {
                    "relation": "Note 19 Revenue (+18.9% YoY) vs. Note 24 Finance Costs (-30% YoY)",
                    "finding": "Operating leverage + deleveraging drove 74% net profit expansion in FY2025.",
                    "edge_type": "BULLISH_QUALITY_COMPOUNDER",
                },
            ],
        },
    },

    "PORT": {
        "ticker": "PORT",
        "name": "East African Portland Cement Plc",
        "sector": "Construction & Allied",
        "price_kes": 98.25,
        "fair_value_kes": 115.00,
        "holding_window": "Event-Driven (Land Monetization & Strategic Investor Turnaround)",
        "customer_dna": (
            "Historic Blue Triangle cement producer at Athi River with a massive 10,000+ acre land bank valued at "
            "over KES 21B on the balance sheet alongside GoK / NSSF / Kalahari Cement shareholding."
        ),
        "revenue_composition": {
            "nii_pct": 85.0,
            "nfi_pct": 15.0,
            "high_margin_segment": "Athi River Land Monetization / Fair-Value Revaluations & Quarry Sales (15% cash / major NAV)",
            "high_volume_segment": "Blue Triangle OPC & PPC Cement Manufacturing (85% revenue, historically negative gross margin)",
        },
        "supply_chain": {
            "upstream_inputs": ["Limestone Quarries", "Clinker & Coal Imports", "Grid Electricity & Legacy Plant Maintenance"],
            "downstream_buyers": ["Kenyan Infrastructure Contractors", "Hardware Distributors", "GoK / Land Buyers"],
            "macro_sensitivities": ["Cement Pricing Competition (Devki/Bamburi/Savannah)", "Athi River Land Encroachment & Sales"],
        },
        "audited_7yr": {
            "years": YEARS,
            "revenue_kes_b": [2.85, 2.47, 2.76, 2.09, 2.95, 3.28, 3.60],
            "net_profit_kes_b": [-3.36, -2.77, 1.89, 0.54, -1.36, 1.07, 0.45],
            "operating_cash_flow_kes_b": [-0.95, -0.82, -0.60, -0.75, -0.88, -0.92, -0.45],
            "eps_kes": [-37.36, -30.76, 20.97, 6.02, -15.07, 11.86, 5.00],
            "dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "special_dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "directors_fees_kes_m": [28.0, 26.0, 27.0, 29.0, 31.0, 33.0, 34.0],
            "npl_ratio_pct": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        },
        "catalyst_calendar": {
            "next_event": "Athi River Land Sales, Plant Kiln Refurbishment & Strategic Shareholder Restructuring",
            "expected_window": "Event-Driven Corporate Action",
            "book_closure_est": "N/A (Asset-Play / Restructuring)",
            "ex_div_drop_avg_pct": 0.0,
            "ex_div_recovery_days": 0,
            "dividend_raise_prob_pct": 10,
        },
        "forensic_annual_report": {
            "ceo_chairman_statement": {
                "stated_narrative": "Emphasizes kiln refurbishment, cost restructuring, and land regularization to return core cement operations to profitability.",
                "promise_vs_delivery": "Core operations still posted a KES -1.96B operating loss in FY2024; headline KES 1.07B profit came entirely from KES 3.03B investment property revaluation.",
                "truth_score": 58,
                "skeptical_verdict": "PURE LAND-BANK ASSET PLAY vs. OPERATING BLEED: Do not mistake paper revaluation gains (Note 18: KES 21.2B investment property) for cash earnings — cement cost of sales (KES 4.06B) exceeded revenue (KES 3.28B) in FY2024.",
            },
            "directors_section": {
                "key_principals": ["National Treasury (25.3%)", "NSSF (27.0%)", "Kalahari Cement / Bamburi Legacy Block (41.7%)"],
                "insider_signal": "Kalahari Cement's acquisition of the Holcim/Bamburi stake is the major governance catalyst to fix plant utilization.",
            },
            "auditor_kams": {
                "auditor": "Office of the Auditor-General (Kenya)",
                "opinion": "Emphasis of Matter — Material Uncertainty Related to Going Concern",
                "key_audit_matters": [
                    "KAM 1 (Going Concern & Negative Working Capital).",
                    "KAM 2 (Note 18 - Valuation & Encroachment Disputes on Athi River Investment Properties).",
                ],
            },
            "notes_cross_relations": [
                {
                    "relation": "Statement of Profit or Loss Operating Loss (-KES 1.96B) vs. Note 18 Fair Value Gain (+KES 3.03B)",
                    "finding": "Headline profitability is 100% non-cash land revaluation; cash solvency depends on actual land sale proceeds and kiln turnaround.",
                    "edge_type": "FORENSIC_RED_FLAG",
                },
            ],
        },
    },

    "CGEN": {
        "ticker": "CGEN",
        "name": "Car and General (Kenya) Plc",
        "sector": "Automobiles & Accessories",
        "price_kes": 260.00,
        "fair_value_kes": 310.00,
        "holding_window": "1-3 Months (East Africa Mobility, Cummins & Watu Credit Equity Play)",
        "customer_dna": (
            "East Africa's premier distributor of TVS motorcycles, Piaggio tuk-tuks, Cummins generators, "
            "Garuda poultry equipment, prime commercial property, and a strategic associate stake in Watu Credit."
        ),
        "revenue_composition": {
            "nii_pct": 66.0,
            "nfi_pct": 34.0,
            "high_margin_segment": "Cummins Power Generation JV, Prime Real Estate & Watu Credit Associate Income (34%)",
            "high_volume_segment": "TVS Two-Wheelers, Piaggio Three-Wheelers & Spare Parts across East Africa (66%)",
        },
        "supply_chain": {
            "upstream_inputs": ["TVS Motor (India) & Piaggio Imports (USD)", "Cummins Engines", "Bank Trade Finance"],
            "downstream_buyers": ["Boda-Boda & Tuk-Tuk Riders (Financed via Watu Credit)", "Industrial Backup-Power Clients"],
            "macro_sensitivities": ["KES/USD & TZS/UGX FX Rates", "Asset-Finance Credit Availability for Riders"],
        },
        "audited_7yr": {
            "years": YEARS,
            "revenue_kes_b": [12.0, 12.1, 17.0, 19.6, 25.4, 21.8, 24.5],
            "net_profit_kes_b": [0.19, 0.27, 0.89, 0.68, -0.27, 0.53, 1.22],
            "operating_cash_flow_kes_b": [0.65, 0.92, 1.45, 0.95, 0.41, 0.88, 1.55],
            "eps_kes": [4.62, 6.84, 22.12, 8.48, -3.33, 6.46, 30.50],
            "dps_kes": [0.80, 0.80, 3.20, 0.80, 0.00, 0.80, 3.42],
            "special_dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "directors_fees_kes_m": [28.0, 29.0, 34.0, 38.0, 42.0, 44.0, 48.0],
            "npl_ratio_pct": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        },
        "catalyst_calendar": {
            "next_event": "Watu Credit / Cummins Associate Earnings & FY2025-2026 Dividend Expansion",
            "expected_window": "1-2 Months Around Results",
            "book_closure_est": "May / June",
            "ex_div_drop_avg_pct": -5.5,
            "ex_div_recovery_days": 15,
            "dividend_raise_prob_pct": 85,
        },
        "forensic_annual_report": {
            "ceo_chairman_statement": {
                "stated_narrative": "Vijay Gidoomal highlights strong recovery from the 15-month FY2023 FX shock into KES 526M profit in FY2024 and accelerating FY2025/26 earnings.",
                "promise_vs_delivery": "Normalized FX eliminated massive translation losses while Watu Credit & Cummins JVs compounded associate value.",
                "truth_score": 86,
                "skeptical_verdict": "HIDDEN FINTECH & PROPERTY GEM: Beyond TVS/Piaggio distribution, Note 15 (KES 3.05B Investment Property) and Note 22 (KES 1.24B Associates — Cummins C&G & Watu) anchor huge intrinsic NAV.",
            },
            "directors_section": {
                "key_principals": ["Vijay Gidoomal (Group CEO / Controlling Family)", "Nicholas Ng'ang'a (Chair)"],
                "insider_signal": "Tightly held family-controlled float creates explosive re-ratings whenever earnings inflect upward.",
            },
            "auditor_kams": {
                "auditor": "Deloitte & Touche Kenya",
                "opinion": "Unqualified (Clean)",
                "key_audit_matters": ["KAM 1 (Valuation of Investment Properties & Inventory Obsolescence across Regional Branches)."],
            },
            "notes_cross_relations": [
                {
                    "relation": "Note 22 Share of Profit of Associates (Cummins & Watu) vs. Core Distribution Margin",
                    "finding": "High-margin JV and fintech associate earnings now drive a disproportionate share of Group net profit.",
                    "edge_type": "BULLISH_HIDDEN_RESERVE",
                },
            ],
        },
    },

    "TPSE": {
        "ticker": "TPSE",
        "name": "TPS Eastern Africa (Serena) Plc",
        "sector": "Commercial & Services",
        "price_kes": 17.30,
        "fair_value_kes": 23.50,
        "holding_window": "2-4 Months (East Africa Luxury Tourism & Deleveraging Play)",
        "customer_dna": (
            "AKFED-backed luxury safari lodges and city hotels operator (Serena Hotels) spanning Kenya, Tanzania, "
            "Uganda, Rwanda, and DRC with USD-denominated tourism revenues."
        ),
        "revenue_composition": {
            "nii_pct": 70.0,
            "nfi_pct": 30.0,
            "high_margin_segment": "USD Safari Lodges (Maasai Mara, Serengeti, Ngorongoro, Lake Manyara — 70%)",
            "high_volume_segment": "City Business Hotels & Conferencing (Nairobi, Kampala, Kigali — 30%)",
        },
        "supply_chain": {
            "upstream_inputs": ["Hospitality Staff Payroll", "Energy/Water & Food Supplies", "USD Development Bank Debt"],
            "downstream_buyers": ["International Luxury Safari Tourists (USD/EUR)", "Diplomatic & Corporate Conferences"],
            "macro_sensitivities": ["Regional Tourism Arrivals & Travel Advisories", "USD/KES FX Impact on Dollar Debt"],
        },
        "audited_7yr": {
            "years": YEARS,
            "revenue_kes_b": [6.88, 1.92, 3.06, 6.66, 9.68, 10.19, 10.60],
            "net_profit_kes_b": [0.18, -1.16, -0.63, 0.30, 0.46, 1.32, 0.95],
            "operating_cash_flow_kes_b": [0.95, -0.48, 0.25, 1.42, 2.15, 2.45, 2.30],
            "eps_kes": [0.99, -6.38, -3.47, 1.66, 2.21, 7.04, 5.20],
            "dps_kes": [0.35, 0.00, 0.00, 0.00, 0.00, 0.35, 0.50],
            "special_dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "directors_fees_kes_m": [26.0, 18.0, 20.0, 24.0, 28.0, 31.0, 33.0],
            "npl_ratio_pct": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        },
        "catalyst_calendar": {
            "next_event": "Peak Safari Season Occupancy, USD Debt Paydown & Dividend Normalization",
            "expected_window": "2-3 Months Around Annual / H1 Results",
            "book_closure_est": "June / July",
            "ex_div_drop_avg_pct": -4.5,
            "ex_div_recovery_days": 18,
            "dividend_raise_prob_pct": 70,
        },
        "forensic_annual_report": {
            "ceo_chairman_statement": {
                "stated_narrative": "Highlights record revenue crossing KES 10.19B in FY2024 with net profit nearly tripling to KES 1.32B as safari ADR surged.",
                "promise_vs_delivery": "Post-COVID recovery delivered KES 2.45B EBITDA in FY2024 while KES appreciation slashed FX finance costs from KES 1.59B to KES 671M.",
                "truth_score": 84,
                "skeptical_verdict": "DEEP DISCOUNT TO REPLACEMENT VALUE: Trading at ~2.5x FY2024 earnings despite owning irreplaceable Serengeti/Mara/Nairobi Serena properties. Watch Note 16 USD borrowings and FY2025 profit-warning headwinds from regional unrest.",
            },
            "directors_section": {
                "key_principals": ["AKFED / TPS Holdings (45%+)", "Mahmud Jan Mohamed (MD)", "Francis Okomo-Okello (Chair)"],
                "insider_signal": "AKFED provided patient shareholder loans through COVID instead of diluting minorities at distressed prices.",
            },
            "auditor_kams": {
                "auditor": "PwC Kenya",
                "opinion": "Unqualified (Clean)",
                "key_audit_matters": ["KAM 1 (Impairment Assessment of Goodwill & Hotel Property Revaluations across Tanzania/Uganda/DRC)."],
            },
            "notes_cross_relations": [
                {
                    "relation": "Note 10 Finance Costs Drop (KES 1.59B -> KES 0.67B) vs. Profit Surge (+188%)",
                    "finding": "KES strengthening turned FX debt revaluation drag into a KES 879M finance income tailwind in FY2024.",
                    "edge_type": "TURNAROUND_CATALYST",
                },
            ],
        },
    },

    "SGL": {
        "ticker": "SGL",
        "name": "The Standard Group Plc",
        "sector": "Commercial & Services",
        "price_kes": 5.76,
        "fair_value_kes": 6.50,
        "holding_window": "High-Risk Turnaround / Rights Issue Watch Only",
        "customer_dna": (
            "Kenya's second-largest multimedia house (The Standard newspaper, KTN News, Radio Maisha, Spice FM, "
            "Standard Digital), undergoing deep debt restructuring and a KES 1.5B rights issue."
        ),
        "revenue_composition": {
            "nii_pct": 65.0,
            "nfi_pct": 35.0,
            "high_margin_segment": "Radio Maisha, Digital Advertising & Commercial Printing (35%)",
            "high_volume_segment": "Legacy Print Newspaper Circulation & Free-to-Air TV (KTN, 65%)",
        },
        "supply_chain": {
            "upstream_inputs": ["Imported Newsprint", "Editorial Payroll (Historical Arrears)", "Bank Overdrafts & Statutory Payables"],
            "downstream_buyers": ["Government Agencies (GoK)", "Kenyan Corporates & SME Advertisers"],
            "macro_sensitivities": ["Rights Issue Capital Injection", "GoK Ad Spend & Print Secular Decline"],
        },
        "audited_7yr": {
            "years": YEARS,
            "revenue_kes_b": [4.13, 3.09, 3.21, 2.75, 2.38, 1.84, 1.70],
            "net_profit_kes_b": [-0.48, -0.30, -0.07, -0.86, -1.26, -1.10, -0.65],
            "operating_cash_flow_kes_b": [0.15, -0.10, 0.12, -0.28, -0.45, -0.38, -0.15],
            "eps_kes": [-5.96, -3.79, -0.90, -10.58, -14.27, -13.46, -7.95],
            "dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "special_dps_kes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "directors_fees_kes_m": [24.0, 21.0, 22.0, 23.0, 22.0, 20.0, 18.0],
            "npl_ratio_pct": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        },
        "catalyst_calendar": {
            "next_event": "CMA-Approved KES 1.5B Rights Issue Completion & Cost Restructuring",
            "expected_window": "Event-Driven Restructuring",
            "book_closure_est": "N/A (Distressed Turnaround)",
            "ex_div_drop_avg_pct": 0.0,
            "ex_div_recovery_days": 0,
            "dividend_raise_prob_pct": 5,
        },
        "forensic_annual_report": {
            "ceo_chairman_statement": {
                "stated_narrative": "Focuses on radical headcount restructuring, digital pivot, and CMA-approved KES 1.5B rights issue to fix negative equity.",
                "promise_vs_delivery": "Revenue fell 55% over 5 years (KES 4.13B -> KES 1.84B in FY2024) while cumulative losses eroded shareholder equity.",
                "truth_score": 52,
                "skeptical_verdict": "SEVERE GOING-CONCERN DISTRESS: Five straight years of heavy net losses (-KES 1.10B in FY2024, EPS -13.46) plus KES 242M ECL write-offs. Avoid until Rights Issue closes and cash flow turns positive.",
            },
            "directors_section": {
                "key_principals": ["SNG Holdings (69.2%)", "Dr. Julius Kipngetich (Chair)", "Chaacha Mwita / Marion Gathoga (Leadership)"],
                "insider_signal": "Anchor shareholder SNG Holdings' commitment to the Rights Issue is the sole solvency lifeline.",
            },
            "auditor_kams": {
                "auditor": "PwC Kenya",
                "opinion": "Material Uncertainty Related to Going Concern",
                "key_audit_matters": [
                    "KAM 1 (Going Concern — Negative Working Capital & Accumulated Losses).",
                    "KAM 2 (Note 12(b) - Expected Credit Losses on Government & Agency Receivables).",
                ],
            },
            "notes_cross_relations": [
                {
                    "relation": "Note 8 Revenue Contraction (-22.6% in FY24) vs. Note 12(a) Admin & Operating Costs (KES 1.89B)",
                    "finding": "Admin expenses alone exceeded total Group revenue (KES 1.84B) in FY2024, confirming urgent need for debt/cost restructuring.",
                    "edge_type": "FORENSIC_RED_FLAG",
                },
            ],
        },
    },
}
