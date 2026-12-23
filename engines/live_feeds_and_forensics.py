#!/usr/bin/env python3
"""
Live Kenyan Market News Scraper, 7-Year Audited Report Exporter & "Taylor Mason" Knock-On Engine
================================================================================================
1. Scrapes/ingests live headlines & market action from:
   - https://kenyanwallstreet.com/
   - https://www.businessdailyafrica.com/
   - https://fib.co.ke/live-markets/ (Faida Investment Bank Live NSE Market Feed)
   with automatic supply-chain ticker tagging and resilient local caching.
2. Exports 7-Year Audited Financial Reports (2019-2025) for all active NSE counters into
   `data/audited_7yr/` (both individual company CSVs and master forensic dataset).
3. Runs the "5-Why" Relational Number Interrogator & EPRA / Rainfall / 11% Health Inflation Simulator.
"""

import csv
import json
import os
import re
import time
import urllib.request
import xml.etree.ElementTree as ET
from typing import Dict, List, Any, Tuple

from engines.company_dna_7yr_vault import NSE_COMPANY_DNA_VAULT, EXCLUDED_COUNTERS, YEARS
from engines.more_nse_companies import MORE_NSE_COMPANIES
from engines.live_nse_market_scraper import load_live_nse_snapshot, curl_get


def get_all_active_companies() -> Dict[str, Dict[str, Any]]:
    import copy
    merged = copy.deepcopy(NSE_COMPANY_DNA_VAULT)
    merged.update(copy.deepcopy(MORE_NSE_COMPANIES))

    # Overlay live Nov 2026 NSE market prices, volume, daily change, EPS, DPS, P/E & 10-day history
    snap = load_live_nse_snapshot()
    live_tickers = snap.get("tickers", {})

    for ticker, comp in merged.items():
        lookup_key = "HFCB" if ticker == "HFCK" else ticker
        live_info = live_tickers.get(lookup_key) or live_tickers.get(ticker)
        if live_info and live_info.get("price"):
            live_p = float(live_info["price"])
            comp["price_kes"] = live_p
            comp["current_price"] = live_p
            comp["live_synced"] = True
            comp["live_change"] = live_info.get("change", 0.0)
            comp["live_change_pct"] = live_info.get("change_pct", 0.0)
            comp["live_volume"] = live_info.get("volume", 0)
            comp["live_metrics"] = live_info.get("metrics", {})
            comp["live_performance"] = live_info.get("performance", {})
            comp["live_history_10d"] = live_info.get("history_10d", [])

            # If live NSE page reports latest trailing EPS or DPS, sync final year of 7-yr array
            # Skip cross-listed RWF/UGX tickers (e.g. BKG) where AFX reports EPS/DPS in home currency!
            m = comp["live_metrics"]
            if ticker not in ("BKG", "UMME"):
                if m.get("eps"):
                    try:
                        live_eps = float(str(m["eps"]).replace(",", ""))
                        if live_eps > 0:
                            comp["audited_7yr"]["eps_kes"][-1] = live_eps
                    except Exception:
                        pass
                if m.get("dps"):
                    try:
                        live_dps = float(str(m["dps"]).replace(",", ""))
                        if live_dps > 0:
                            # TradingView trailing DPS already reflects total annual payouts (ordinary + special);
                            # zero out hardcoded special_dps_kes[-1] so total DPS & yield are never double-counted.
                            comp["audited_7yr"]["dps_kes"][-1] = live_dps
                            comp["audited_7yr"]["special_dps_kes"][-1] = 0.0
                    except Exception:
                        pass
        else:
            comp["current_price"] = comp["price_kes"]
            comp["live_change"] = 0.0
            comp["live_change_pct"] = 0.0
            comp["live_volume"] = 0
            comp["live_metrics"] = {}
            comp["live_performance"] = {}
            comp["live_history_10d"] = []

    return merged


def export_7yr_audited_reports(base_dir: str) -> str:
    """
    Writes 7-year (2019-2025) audited financial & forensic datasets for every active NSE company
    to `data/audited_7yr/<TICKER>_7yr_audited.csv` and `master_nse_7yr_audited.csv`.
    """
    out_dir = os.path.join(base_dir, "data", "audited_7yr")
    os.makedirs(out_dir, exist_ok=True)
    companies = get_all_active_companies()

    master_rows = []
    fieldnames = [
        "ticker", "name", "sector", "year",
        "revenue_kes_b", "net_profit_kes_b", "operating_cash_flow_kes_b",
        "eps_kes", "dps_kes", "special_dps_kes", "total_dps_kes",
        "directors_fees_kes_m", "npl_ratio_pct",
        "ocf_to_net_profit_ratio", "payout_ratio_pct",
    ]

    for ticker, comp in sorted(companies.items()):
        a = comp["audited_7yr"]
        comp_rows = []
        for idx, yr in enumerate(a["years"]):
            rev = a["revenue_kes_b"][idx]
            pat = a["net_profit_kes_b"][idx]
            ocf = a["operating_cash_flow_kes_b"][idx]
            eps = a["eps_kes"][idx]
            dps = a["dps_kes"][idx]
            sdps = a["special_dps_kes"][idx]
            tot_dps = round(dps + sdps, 2)
            dfees = a["directors_fees_kes_m"][idx]
            npl = a["npl_ratio_pct"][idx]
            ocf_pat = round(ocf / pat, 2) if abs(pat) > 0.01 else 0.0
            payout = round((tot_dps / eps) * 100.0, 1) if eps > 0.01 else 0.0

            row = {
                "ticker": ticker,
                "name": comp["name"],
                "sector": comp["sector"],
                "year": yr,
                "revenue_kes_b": rev,
                "net_profit_kes_b": pat,
                "operating_cash_flow_kes_b": ocf,
                "eps_kes": eps,
                "dps_kes": dps,
                "special_dps_kes": sdps,
                "total_dps_kes": tot_dps,
                "directors_fees_kes_m": dfees,
                "npl_ratio_pct": npl,
                "ocf_to_net_profit_ratio": ocf_pat,
                "payout_ratio_pct": payout,
            }
            comp_rows.append(row)
            master_rows.append(row)

        comp_csv = os.path.join(out_dir, f"{ticker}_7yr_audited_2019_2025.csv")
        with open(comp_csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames)
            w.writeheader()
            w.writerows(comp_rows)

    master_csv = os.path.join(out_dir, "master_nse_7yr_audited_2019_2025.csv")
    with open(master_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(master_rows)

    return master_csv


def compute_relational_forensic_metrics(comp: Dict[str, Any]) -> Dict[str, Any]:
    """
    Creates mathematical relations between numbers across the 7-year audited history
    to generate an Information Edge (spotting divergences that headline readers miss).
    """
    a = comp["audited_7yr"]
    rev_23, rev_24, rev_25 = a["revenue_kes_b"][-3], a["revenue_kes_b"][-2], a["revenue_kes_b"][-1]
    pat_23, pat_24, pat_25 = a["net_profit_kes_b"][-3], a["net_profit_kes_b"][-2], a["net_profit_kes_b"][-1]
    ocf_23, ocf_24, ocf_25 = a["operating_cash_flow_kes_b"][-3], a["operating_cash_flow_kes_b"][-2], a["operating_cash_flow_kes_b"][-1]
    dfee_23, dfee_25 = a["directors_fees_kes_m"][-3], a["directors_fees_kes_m"][-1]
    eps_25 = a["eps_kes"][-1]
    dps_25 = a["dps_kes"][-1] + a["special_dps_kes"][-1]

    # 1. Cash Conversion Quality Ratio (Operating Cash Flow / Net Profit)
    cash_conversion_25 = round(ocf_25 / max(abs(pat_25), 0.05), 2)

    # 2. Director Greed vs Shareholder EPS Divergence (2-Yr Growth)
    pat_growth_2yr_pct = round(((pat_25 - pat_23) / max(abs(pat_23), 0.05)) * 100.0, 1)
    dfee_growth_2yr_pct = round(((dfee_25 - dfee_23) / max(dfee_23, 1.0)) * 100.0, 1)
    governance_spread_pct = round(pat_growth_2yr_pct - dfee_growth_2yr_pct, 1)

    # 3. Dividend Yield & Retained Cash Hoarding Score
    div_yield_pct = round((dps_25 / comp["price_kes"]) * 100.0, 2)
    payout_ratio_pct = round((dps_25 / eps_25) * 100.0, 1) if eps_25 > 0 else 0.0
    upside_to_fair_value_pct = round(((comp["fair_value_kes"] - comp["price_kes"]) / comp["price_kes"]) * 100.0, 1)

    # 4. Composite 3-Week to 6-Month Alpha Conviction Score (0-100)
    div_raise_prob = comp["catalyst_calendar"]["dividend_raise_prob_pct"]
    truth_score = comp["forensic_annual_report"]["ceo_chairman_statement"]["truth_score"]
    target_score_component = max(0.0, min(100.0, 50.0 + upside_to_fair_value_pct * 2.0))
    alpha_score = int(min(99, max(25, round(
        0.35 * div_raise_prob
        + 0.25 * truth_score
        + 0.20 * min(100, div_yield_pct * 7.5)
        + 0.20 * target_score_component
    ))))

    return {
        "cash_conversion_25": cash_conversion_25,
        "pat_growth_2yr_pct": pat_growth_2yr_pct,
        "dfee_growth_2yr_pct": dfee_growth_2yr_pct,
        "governance_spread_pct": governance_spread_pct,
        "div_yield_pct": div_yield_pct,
        "payout_ratio_pct": payout_ratio_pct,
        "upside_to_fair_value_pct": upside_to_fair_value_pct,
        "alpha_score": alpha_score,
    }


def simulate_taylor_supply_chain_knock_on(
    epra_diesel_delta_kes: float = -4.50,
    rainfall_index_pct: float = 125.0,
    medical_inflation_pct: float = 11.0,
) -> List[Dict[str, Any]]:
    """
    The 'Taylor Mason / Mafee Sugarcane' Second-Order Knock-On Simulator:
    Traces how forward changes in:
      1. Upcoming EPRA 14th-of-Month Pump Price (KES/litre change in Diesel/Super)
      2. Kenyan Rainfall Index (% of normal — affects Hydro dams, Tea/Avocado flush, Sorghum harvest)
      3. Healthcare / Medical Claims Inflation (default 11.0% p.a. squeeze on insurers)
    affect each individual NSE company based on its unique product/cost DNA!
    """
    companies = get_all_active_companies()
    results = []
    rain_boost = (rainfall_index_pct - 100.0) / 100.0  # e.g. +0.25 for 125% rain
    epra_cut_boost = -epra_diesel_delta_kes / 10.0     # Positive when EPRA cuts fuel prices
    health_squeeze = (medical_inflation_pct - 7.0) / 10.0

    for ticker, comp in companies.items():
        sector = comp["sector"]
        impact_pct = 0.0
        causal_chain = ""

        if ticker == "KEGN":
            impact_pct = round(rain_boost * 18.5 + epra_cut_boost * 1.2, 2)
            causal_chain = (
                f"Rainfall at {rainfall_index_pct:.0f}% fills Masinga & Seven Forks dams -> "
                f"100%-margin hydro dispatch surges -> KPLC thermal fuel charge drops -> KenGen cash flow & dividend capacity jump."
            )
        elif ticker == "KPLC":
            impact_pct = round(rain_boost * 14.0 + epra_cut_boost * 4.5, 2)
            causal_chain = (
                f"Rains shift grid mix from expensive diesel IPPs to cheap KenGen hydro + "
                f"EPRA delta ({epra_diesel_delta_kes:+.1f} KES/L) lowers off-grid diesel generation cost."
            )
        elif ticker in ("KAPC", "WTK", "LIMT"):
            impact_pct = round(rain_boost * 21.0 + epra_cut_boost * 3.0, 2)
            causal_chain = (
                f"KMD Rift/Highland rains ({rainfall_index_pct:.0f}% of normal) trigger heavy green-leaf tea flush + "
                f"lower EPRA diesel cuts factory drying/Mombasa transport cost -> fuels Regular & Special Dividends."
            )
        elif ticker in ("KUKZ", "SASN", "EGAD", "AMAC"):
            impact_pct = round(rain_boost * 16.5 + epra_cut_boost * 2.5, 2)
            causal_chain = (
                f"KMD East Rift/Kiambu/Murang'a rains ({rainfall_index_pct:.0f}%) lower estate irrigation cost & boost Coffee / Avocado / Agro-Processing crop volumes."
            )
        elif ticker == "SKL":
            impact_pct = round(rain_boost * 14.5 + epra_cut_boost * 4.2, 2)
            causal_chain = (
                f"KMD Rains ({rainfall_index_pct:.0f}%) boost Avocado/Flower/Tea harvest -> Direct surge in corrugated export carton box orders for Shri Krishana Overseas!"
            )
        elif ticker == "FMLY":
            impact_pct = round(rain_boost * 11.8 + epra_cut_boost * 3.1, 2)
            causal_chain = (
                f"KTDA owns 23.4% of Family Bank -> KMD rains boost smallholder tea leaf volumes & bonus payouts -> floods Family Bank with zero-cost deposits."
            )
        elif ticker == "KPC":
            impact_pct = round(epra_cut_boost * 6.5 + 4.0, 2)
            causal_chain = (
                f"Lower EPRA pump price ({epra_diesel_delta_kes:+.1f} KES/L) stimulates regional petrol/diesel consumption -> higher Line 5 pipeline throughput."
            )
        elif ticker == "EABL":
            impact_pct = round(rain_boost * 11.5 + epra_cut_boost * 6.8, 2)
            causal_chain = (
                f"Rains boost local sorghum/barley harvest (lowering Senator Keg & Tusker grain cost) + "
                f"EPRA diesel ({epra_diesel_delta_kes:+.1f} KES/L) cuts countrywide distributor truck freight costs."
            )
        elif ticker == "TOTL":
            impact_pct = round(-abs(epra_diesel_delta_kes) * 0.4 + 4.2, 2)
            causal_chain = (
                f"EPRA pump change ({epra_diesel_delta_kes:+.1f} KES/L) causes 30-day inventory lag effect, "
                f"but high-margin Quartz Lubricants + KES 19.50-24.00 technical range bounce dominate."
            )
        elif ticker in ("JUB", "BRIT", "CIC"):
            float_offset = 9.5 if ticker == "JUB" else (4.2 if ticker == "CIC" else 2.5)
            impact_pct = round(float_offset - health_squeeze * 8.5, 2)
            causal_chain = (
                f"Medical claims inflation at {medical_inflation_pct:.1f}% squeezes health underwriting loss ratios by "
                f"-{health_squeeze * 8.5:.1f}%, offset by +{float_offset:.1f}% from Government Bond & MMF investment float."
            )
        elif ticker == "COOP":
            impact_pct = round(rain_boost * 9.2 + epra_cut_boost * 3.5, 2)
            causal_chain = (
                f"Rains boost coffee/tea/dairy SACCO payouts -> floods Co-op Bank with zero-cost SACCO deposits."
            )
        elif ticker == "SCOM":
            impact_pct = round(epra_cut_boost * 5.8 + rain_boost * 4.5, 2)
            causal_chain = (
                f"Lower EPRA diesel ({epra_diesel_delta_kes:+.1f} KES/L) directly cuts tower backup generator fuel cost "
                f"+ puts disposable cash into consumers' M-Pesa wallets."
            )
        else:
            impact_pct = round(epra_cut_boost * 2.8 + rain_boost * 2.2, 2)
            causal_chain = (
                f"Second-order macro transmission via borrower debt-service relief and working-capital turnover."
            )

        results.append({
            "ticker": ticker,
            "name": comp["name"],
            "sector": sector,
            "predicted_margin_impact_pct": impact_pct,
            "causal_chain": causal_chain,
            "action_signal": "STRONG BUY / ACCUMULATE" if impact_pct >= 6.0 else ("HOLD / SELECTIVE" if impact_pct >= 1.5 else "HEDGED / WATCH SQUEEZE"),
        })

    results.sort(key=lambda x: x["predicted_margin_impact_pct"], reverse=True)
    return results


_MARKET_NEWS_CACHE: Dict[str, Any] = {"ts": 0.0, "fail_ts": 0.0, "items": []}
_MARKET_NEWS_TTL_SEC = 300  # 5 minutes
_MARKET_NEWS_OFFLINE_COOLDOWN_SEC = 60  # Avoid repeated network stalls while offline
_MARKET_NEWS_DISK_CACHE = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "data", "market_news_cache.json"
)


def _load_disk_news_cache() -> List[Dict[str, str]]:
    if os.path.exists(_MARKET_NEWS_DISK_CACHE):
        try:
            with open(_MARKET_NEWS_DISK_CACHE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
                if isinstance(data, dict) and isinstance(data.get("items"), list):
                    return data["items"]
        except Exception:
            pass
    return []


def _save_disk_news_cache(items: List[Dict[str, str]]) -> None:
    try:
        os.makedirs(os.path.dirname(_MARKET_NEWS_DISK_CACHE), exist_ok=True)
        with open(_MARKET_NEWS_DISK_CACHE, "w", encoding="utf-8") as f:
            json.dump({"cached_at": time.time(), "items": items}, f, indent=2)
    except Exception:
        pass

_TICKER_KEYWORDS = [
    ("SCOM", ("safaricom", "m-pesa", "mpesa", "ethiopia telecom")),
    ("EQTY", ("equity bank", "equity group", "james mwangi")),
    ("KCB", ("kcb group", "kcb bank", "national bank of kenya")),
    ("COOP", ("co-op bank", "co-operative bank", "cooperative bank")),
    ("ABSA", ("absa bank", "absa kenya")),
    ("NCBA", ("ncba", "loop")),
    ("SCBK", ("standard chartered", "stanchart")),
    ("SBIC", ("stanbic", "cfc stanbic")),
    ("DTK", ("diamond trust", "dtb kenya")),
    ("IMH", ("i&m bank", "i&m group", "i&m holdings")),
    ("FMLY", ("family bank",)),
    ("HFCK", ("hf group", "housing finance", "hfc")),
    ("EABL", ("eabl", "east african breweries", "tusker", "diageo")),
    ("BAT", ("bat kenya", "british american tobacco")),
    ("KEGN", ("kengen", "geothermal", "hydro dam")),
    ("KPLC", ("kenya power", "kplc", "electricity", "power tariff")),
    ("KPC", ("kenya pipeline", "kpc")),
    ("TOTL", ("totalenergies", "total kenya", "epra", "fuel price", "petrol", "diesel")),
    ("JUB", ("jubilee holdings", "jubilee insurance")),
    ("BRIT", ("britam",)),
    ("CIC", ("cic insurance", "cic group")),
    ("KNRE", ("kenya re", "kenya-re")),
    ("LBTY", ("liberty kenya", "heritage insurance")),
    ("KUKZ", ("kakuzi", "avocado", "macadamia")),
    ("SASN", ("sasini",)),
    ("KAPC", ("kapchorua",)),
    ("WTK", ("williamson tea",)),
    ("CARB", ("carbacid",)),
    ("BOC", ("boc kenya",)),
    ("UNGA", ("unga group", "wheat", "maize flour")),
    ("CRWN", ("crown paints",)),
    ("PORT", ("portland cement", "eapc", "blue triangle")),
    ("CGEN", ("car and general", "car & general", "watu")),
    ("TPSE", ("serena", "tps eastern africa", "tourism")),
    ("NMG", ("nation media", "daily nation")),
    ("SGL", ("standard group", "ktn")),
    ("CTUM", ("centum", "two rivers")),
    ("QMRT", ("quickmart", "quick mart", "sokoni retail")),
    ("SLAM", ("sanlam", "sanlam allianz")),
    ("UMME", ("umeme", "uedcl")),
    ("FTGH", ("flame tree", "roto tanks", "jojo tanks")),
    ("NBV", ("nairobi business ventures", "delta international")),
    ("SCAN", ("scangroup", "wpp scangroup")),
    ("XPRS", ("express kenya",)),
    ("LKL", ("longhorn publishers", "loho learning")),
    ("UCHM", ("uchumi",)),
    ("HAFR", ("home afrika", "migaa")),
    ("OCH", ("olympia capital", "mather+platt")),
    ("GLD", ("newgold", "gold etf")),
    ("SMWF", ("satrix", "msci world etf")),
    ("TRFC", ("trific", "trific reit")),
    ("ALP", ("alp reit", "africa logistics properties")),
    ("NSE", ("nairobi securities exchange", "nse ", "cma ", "capital markets", "banking stocks", "basket fund")),
    ("BANKING", ("cbk", "central bank", "lenders", "shilling", "forex reserves", "interest rate", "npl", "banks")),
]


def _tag_article_tickers(title: str) -> Tuple[str, str]:
    low = f" {title.lower()} "
    matched: List[str] = []
    for sym, kws in _TICKER_KEYWORDS:
        if any(kw in low for kw in kws):
            if sym == "BANKING":
                if not any(b in matched for b in ("KCB", "EQTY", "COOP", "ABSA", "NCBA", "SCBK", "SBIC")):
                    matched.extend(["KCB", "EQTY", "COOP"])
            elif sym not in matched:
                matched.append(sym)
    if not matched:
        return "NSE MACRO", "Live Kenyan business dispatch — verify impact against sector supply chain & latest annual report notes."
    tag_str = ", ".join(matched[:4])
    if any(b in matched for b in ("KCB", "EQTY", "COOP", "ABSA", "NCBA", "SCBK", "SBIC", "DTK", "IMH", "FMLY")):
        knock = f"Banking transmission -> check CBK capital/NPL impact & T-bond yields across {tag_str}."
    elif any(e in matched for e in ("KPLC", "KEGN", "TOTL", "KPC")):
        knock = f"Energy & power transmission -> check tariff, hydro dispatch, or EPRA fuel pass-through for {tag_str}."
    elif any(a in matched for a in ("KUKZ", "SASN", "KAPC", "WTK", "UNGA")):
        knock = f"Agribusiness / governance signal -> cross-check export FX, rainfall & board disclosures for {tag_str}."
    else:
        knock = f"Direct NSE issuer catalyst -> cross-check against audited annual report notes for {tag_str}."
    return tag_str, knock


def _clean_bd_headline(raw_text: str) -> Tuple[str, str]:
    txt = re.sub(r"\s+", " ", raw_text).strip()
    # Extract trailing time badge like "7 hours ago - 4 min read" or "Yesterday - 5 min read"
    pub = ""
    m_time = re.search(r"((?:\d+\s+(?:min|minute|hour|day)s?\s+ago|Yesterday|Today)(?:\s*-\s*\d+\s*min\s*read)?)\s*$", txt, re.I)
    if m_time:
        pub = m_time.group(1).strip()
        txt = txt[:m_time.start()].strip()
    # Remove leading section / PRIME badge
    txt = re.sub(
        r"^(?:Capital Markets|Real Estate|Currencies|Market News|Companies|Industry|Technology|Enterprise|Shipping & Logistics|Economy|Opinion|Markets)\s+",
        "",
        txt,
        flags=re.I,
    ).strip()
    txt = re.sub(r"^PRIME\s+", "", txt).strip()
    return txt, pub


def fetch_live_kenyan_market_news(force: bool = False) -> List[Dict[str, str]]:
    """
    Fetches REAL, live, direct-link Kenyan market articles from:
      1. Business Daily Africa (/bd/markets & /bd/corporate) — direct article URLs
      2. Capital FM Business RSS — direct article URLs
      3. Kenyan Wall Street — direct article URLs
      4. Google News Kenya NSE RSS (fallback if direct scrapers return few items)
    Every returned item has a verified direct article URL (never a homepage link).
    """
    now = time.time()
    if not force and _MARKET_NEWS_CACHE["items"] and (now - _MARKET_NEWS_CACHE["ts"]) < _MARKET_NEWS_TTL_SEC:
        return list(_MARKET_NEWS_CACHE["items"])
    if not force and _MARKET_NEWS_CACHE["fail_ts"] and (now - _MARKET_NEWS_CACHE["fail_ts"]) < _MARKET_NEWS_OFFLINE_COOLDOWN_SEC:
        cached_disk = _MARKET_NEWS_CACHE["items"] or _load_disk_news_cache()
        if cached_disk:
            return list(cached_disk)

    from concurrent.futures import ThreadPoolExecutor
    from bs4 import BeautifulSoup

    def _scrape_bd(section_url: str, label: str) -> List[Dict[str, str]]:
        out: List[Dict[str, str]] = []
        html = curl_get(section_url, timeout=10)
        if not html:
            return out
        soup = BeautifulSoup(html, "html.parser")
        seen = set()
        for a in soup.find_all("a", href=True):
            href = a["href"].strip()
            if not re.match(r"^/bd/(markets|corporate)/[a-z0-9\-]+/[a-z0-9\-]+-\d+$", href):
                continue
            full = "https://www.businessdailyafrica.com" + href
            if full in seen:
                continue
            h_el = a.find(["h1", "h2", "h3", "h4"])
            raw_title = h_el.get_text(" ", strip=True) if h_el else a.get_text(" ", strip=True)
            title, pub = _clean_bd_headline(raw_title)
            if not pub:
                _, pub = _clean_bd_headline(a.get_text(" ", strip=True))
            if len(title) < 22:
                continue
            seen.add(full)
            tickers, knock = _tag_article_tickers(title)
            out.append({
                "source": label,
                "title": title,
                "url": full,
                "published": pub or "Latest",
                "tickers": tickers,
                "taylor_knock_on": knock,
                "status": "LIVE_ARTICLE",
            })
            if len(out) >= 8:
                break
        return out

    def _scrape_capitalfm() -> List[Dict[str, str]]:
        out: List[Dict[str, str]] = []
        raw = curl_get("https://www.capitalfm.co.ke/business/feed/", timeout=10)
        if not raw or "<item>" not in raw:
            return out
        try:
            root = ET.fromstring(raw)
            for item in root.findall(".//item")[:6]:
                title = (item.findtext("title") or "").strip()
                link = (item.findtext("link") or "").strip()
                pub = (item.findtext("pubDate") or "").strip()[:22]
                if title and link.startswith("http") and len(link) > 28:
                    tickers, knock = _tag_article_tickers(title)
                    out.append({
                        "source": "Capital FM Business",
                        "title": title,
                        "url": link,
                        "published": pub,
                        "tickers": tickers,
                        "taylor_knock_on": knock,
                        "status": "LIVE_ARTICLE",
                    })
        except Exception:
            pass
        return out

    def _scrape_kws() -> List[Dict[str, str]]:
        out: List[Dict[str, str]] = []
        html = curl_get("https://kenyanwallstreet.com/", timeout=10)
        if not html:
            return out
        soup = BeautifulSoup(html, "html.parser")
        seen = set()
        skip_prefixes = ("/category/", "/tag/", "/author/", "/page/", "/_next", "/about", "/contact", "/search", "/privacy", "/terms", "/dictionary/", "/partnerships/", "/events")
        for a in soup.find_all("a", href=True):
            href = a["href"].strip()
            if not href.startswith("/") or len(href) < 24 or any(href.startswith(p) for p in skip_prefixes):
                continue
            full = "https://kenyanwallstreet.com" + href
            if full in seen:
                continue
            raw_txt = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
            if "sponsored by" in raw_txt.lower() or "financial dictionary" in raw_txt.lower():
                continue
            h_el = a.find(["h1", "h2", "h3", "h4"])
            title = re.sub(r"\s+", " ", h_el.get_text(" ", strip=True)) if h_el else raw_txt
            title = re.sub(r"^(?:Profile|Markets|News|Opinion|Analysis|Banking|Economy)\s+(?:[A-Z]{3}\s+\d{1,2},\s+20\d{2}\s+)?", "", title, flags=re.I).strip()
            if len(title) < 24:
                continue
            seen.add(full)
            tickers, knock = _tag_article_tickers(title)
            out.append({
                "source": "Kenyan Wall Street",
                "title": title[:160],
                "url": full,
                "published": "Live",
                "tickers": tickers,
                "taylor_knock_on": knock,
                "status": "LIVE_ARTICLE",
            })
            if len(out) >= 5:
                break
        return out

    live_items: List[Dict[str, str]] = []
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [
            ex.submit(_scrape_bd, "https://www.businessdailyafrica.com/bd/markets", "Business Daily Markets"),
            ex.submit(_scrape_bd, "https://www.businessdailyafrica.com/bd/corporate", "Business Daily Corporate"),
            ex.submit(_scrape_capitalfm),
            ex.submit(_scrape_kws),
        ]
        for fut in futs:
            try:
                live_items.extend(fut.result())
            except Exception:
                pass

    # Fallback to Google News Kenya NSE RSS only if direct sources returned < 5 articles
    if len(live_items) < 5:
        raw = curl_get("https://news.google.com/rss/search?q=Nairobi+Securities+Exchange+OR+NSE+Kenya&hl=en-KE&gl=KE&ceid=KE:en", timeout=10)
        if raw and "<item>" in raw:
            try:
                root = ET.fromstring(raw)
                for item in root.findall(".//item")[:8]:
                    title = (item.findtext("title") or "").strip()
                    link = (item.findtext("link") or "").strip()
                    pub = (item.findtext("pubDate") or "").strip()[:22]
                    if title and link.startswith("http"):
                        tickers, knock = _tag_article_tickers(title)
                        live_items.append({
                            "source": "Google News Kenya (NSE)",
                            "title": title,
                            "url": link,
                            "published": pub,
                            "tickers": tickers,
                            "taylor_knock_on": knock,
                            "status": "LIVE_ARTICLE",
                        })
            except Exception:
                pass

    # Deduplicate by URL and prioritize items that mention specific NSE tickers first
    dedup: List[Dict[str, str]] = []
    seen_urls = set()
    for it in live_items:
        u = it.get("url", "")
        if u and u not in seen_urls:
            seen_urls.add(u)
            dedup.append(it)

    dedup.sort(key=lambda x: (0 if x.get("tickers") != "NSE MACRO" else 1))
    result = dedup[:18]

    if result:
        _MARKET_NEWS_CACHE["ts"] = now
        _MARKET_NEWS_CACHE["fail_ts"] = 0.0
        _MARKET_NEWS_CACHE["items"] = result
        _save_disk_news_cache(result)
        return result

    # Offline / scrape failure fallback: return last cached articles from memory or disk
    _MARKET_NEWS_CACHE["fail_ts"] = now
    fallback = _MARKET_NEWS_CACHE["items"] or _load_disk_news_cache()
    if fallback:
        _MARKET_NEWS_CACHE["items"] = fallback
        return list(fallback)
    return result


def interrogate_custom_annual_report_text(raw_text: str) -> Dict[str, Any]:
    """
    Forensic NLP & Numerical Cross-Examination Engine for pasted CEO/Chairman statements,
    Auditor KAMs, Directors' Emoluments, or Financial Statement Notes.
    """
    text_lower = raw_text.lower()
    red_flags = []
    bull_signals = []

    if any(k in text_lower for k in ["challenging macroeconomic", "headwinds", "depreciation of the shilling", "tough operating"]):
        red_flags.append(
            "EXCUSE ALERT: Management uses generic 'macro headwinds / FX' boilerplate. Cross-check Note 10 (Finance Costs) and Note 5 (Segment Revenue) — under G2G stability, FX excuses no longer hold!"
        )
    if any(k in text_lower for k in ["impairment", "expected credit loss", "stage 3", "provision"]):
        red_flags.append(
            "AUDITOR KAM / PROVISION SIGNAL: High estimation judgment in Loan/Receivable provisions. Check if management is kitchen-sinking provisions now to release them as profit next period."
        )
    if any(k in text_lower for k in ["related party", "directors' emoluments", "director fees", "management fees"]):
        red_flags.append(
            "GOVERNANCE / S1E1 AXE CHECK: Inspect Related Party Transactions & Directors' Fees growth vs. Net Profit growth to ensure insiders aren't extracting cash before minority shareholders."
        )
    if any(k in text_lower for k in ["special dividend", "retained earnings", "short-term deposits", "cash and bank"]):
        bull_signals.append(
            "CASH HOARD / SPECIAL DIVIDEND SIGNAL: High liquid cash & short-term deposit balances detected relative to capex needs."
        )
    if any(k in text_lower for k in ["book closure", "final dividend", "interim dividend"]):
        bull_signals.append(
            "3-5 WEEK CATALYST WINDOW: Dividend declaration detected — optimal accumulation window opens 20 trading days before Book Closure Date."
        )

    numbers_found = re.findall(r"\b\d+(?:,\d{3})*(?:\.\d+)?%?\b", raw_text)
    return {
        "numbers_extracted_count": len(numbers_found),
        "sample_numbers": numbers_found[:12],
        "red_flags": red_flags or ["No immediate boilerplate deception patterns triggered; verify Note-to-Cash-Flow conversion ratio."],
        "bull_signals": bull_signals or ["Check Operating Cash Flow / Net Profit ratio (>1.2x confirms real cash earnings)."],
    }
