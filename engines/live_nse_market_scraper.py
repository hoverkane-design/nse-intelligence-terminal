import os
import re
import json
import time
import subprocess
from datetime import datetime

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
LIVE_MARKET_CACHE = os.path.join(DATA_DIR, "live_nse_market_snapshot.json")

EXCLUDED_TICKERS = {"BAMB", "CABL", "TCL", "KQ"}

def curl_get(url: str, timeout: int = 20) -> str:
    """Fetch URL using Windows curl.exe to bypass Cloudflare TLS fingerprinting."""
    try:
        cmd = [
            "curl.exe", "-s", "-L", "--max-time", str(timeout),
            "-A", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            url
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
        return res.stdout or ""
    except Exception as e:
        print(f"[curl_get error] {url}: {e}")
        return ""

def scrape_nse_main_table() -> dict:
    """Scrape live share prices, volume, and daily change for all NSE equities from afx.kwayisi.org/nse/."""
    html = curl_get("https://afx.kwayisi.org/nse/")
    if not html:
        return {}

    result = {
        "scraped_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S EAT"),
        "source": "https://afx.kwayisi.org/nse/",
        "nasi_index": None,
        "nasi_change": None,
        "market_cap": None,
        "tickers": {}
    }

    # Extract NASI index: <tr><td>236.81 <span class=lo>(-0.04)</span><td class=hi>+50.23 (26.92%)<td>KES 4.02Tr</table>
    m_nasi = re.search(r"NASI Index.*?<tbody[^>]*><tr><td>([0-9,\.]+)\s*<span[^>]*>\(([^)]+)\)</span><td[^>]*>([^<]+)<td>(KES\s*[0-9\.]+Tr)", html, re.I | re.S)
    if m_nasi:
        result["nasi_index"] = float(m_nasi.group(1).replace(",", ""))
        result["nasi_change"] = m_nasi.group(2).strip()
        result["nasi_ytd"] = m_nasi.group(3).strip()
        result["market_cap"] = m_nasi.group(4).strip()

    # Match rows in the main equity table (unquoted or quoted href, and skip <tr class=ss> suspended stocks):
    row_pattern = re.compile(
        r'<tr([^>]*)><td><a[^>]+href=["\']?https://afx\.kwayisi\.org/nse/([a-z0-9\-]+)\.html["\']?[^>]*>([A-Z0-9\-]+)</a>'
        r'<td><a[^>]*>([^<]+)</a>'
        r'<td[^>]*>([0-9,]*)'
        r'<td[^>]*>([0-9,]+\.[0-9]+)'
        r'<td[^>]*>([+\-]?[0-9\.]*)',
        re.I
    )
    for m in row_pattern.finditer(html):
        tr_attr, slug, ticker, name, vol_str, price_str, chg_str = m.groups()
        ticker = ticker.upper().strip()
        # Exclude suspended stocks (<tr class=ss>) and explicitly excluded tickers
        if "ss" in tr_attr.lower() or ticker in EXCLUDED_TICKERS:
            continue
        vol = int(vol_str.replace(",", "")) if vol_str.strip() else 0
        price = float(price_str.replace(",", ""))
        chg = float(chg_str) if chg_str.strip() and chg_str.strip() not in ("+", "-") else 0.0
        prev_close = round(price - chg, 2)
        chg_pct = round((chg / prev_close) * 100, 2) if prev_close > 0 else 0.0
        result["tickers"][ticker] = {
            "ticker": ticker,
            "slug": slug,
            "name": name.strip(),
            "volume": vol,
            "price": price,
            "change": chg,
            "change_pct": chg_pct,
            "prev_close": prev_close
        }
    return result

def scrape_ticker_detail(ticker: str) -> dict:
    """Scrape detailed valuation metrics, performance table, and 10-day history for a specific NSE ticker."""
    slug = ticker.lower()
    url = f"https://afx.kwayisi.org/nse/{slug}.html"
    html = curl_get(url)
    if not html:
        return {}

    text = re.sub(r"<[^>]+>", " | ", html)
    text = re.sub(r"\s+", " ", text)

    detail = {
        "ticker": ticker.upper(),
        "url": url,
        "scraped_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S EAT"),
        "metrics": {},
        "performance": {},
        "history_10d": []
    }

    # Extract key metrics like Opening, Low/High, EPS, P/E, DPS, Dividend Yield, Market Cap, Shares
    metric_patterns = {
        "open": r"Opening\s*\|\s*([0-9,]+\.[0-9]+)",
        "low_high": r"Low\s*/\s*High\s*\|\s*([0-9,\.\s/]+?)\s*\|",
        "deals": r"Deals\s*\|\s*([0-9,]+)",
        "turnover": r"Turnover\s*\|\s*([0-9,\.]+[KMBT]?)",
        "eps": r"Earnings Per Share\s*\|\s*([+\-]?[0-9,]+\.[0-9]+)",
        "pe_ratio": r"Price/Earnings Ratio\s*\|\s*([0-9,]+\.[0-9]+)",
        "dps": r"Dividend Per Share\s*\|\s*([0-9,]+\.[0-9]+)",
        "div_yield": r"Dividend Yield\s*\|\s*([0-9,]+\.[0-9]+%)",
        "shares_in_issue": r"Shares in Issue\s*\|\s*([0-9,\.]+[MBT]?)",
        "market_cap": r"Market Capitalization\s*\|\s*(KES\s*[0-9,\.]+[MBT]?)",
    }
    for k, pat in metric_patterns.items():
        m = re.search(pat, text, re.I)
        if m:
            detail["metrics"][k] = m.group(1).strip()

    # Extract 1WK | 4WK | 3MO | 6MO | 1YR | YTD performance
    m_perf = re.search(
        r"1WK\s*\|\s*4WK\s*\|\s*3MO\s*\|\s*6MO\s*\|\s*1YR\s*\|\s*YTD\s*\|\s*"
        r"([+\-]?[0-9\.]+%)\s*\|\s*([+\-]?[0-9\.]+%)\s*\|\s*([+\-]?[0-9\.]+%)\s*\|\s*"
        r"([+\-]?[0-9\.]+%)\s*\|\s*([+\-]?[0-9\.]+%)\s*\|\s*([+\-]?[0-9\.]+%)",
        text, re.I
    )
    if m_perf:
        keys = ["1WK", "4WK", "3MO", "6MO", "1YR", "YTD"]
        for k, v in zip(keys, m_perf.groups()):
            detail["performance"][k] = v

    # Extract 10-day trading history rows: Date | Volume | Open | Low | High | Close | Change
    hist_section = re.search(r"Date\s*\|\s*Volume\s*\|\s*Open\s*\|\s*Low\s*\|\s*High\s*\|\s*Close\s*\|\s*Change(.*?)(?:Growth\s*&\s*Valuation|About\s+)", text, re.I)
    if hist_section:
        row_matches = re.findall(
            r"([A-Z][a-z]{2}\s+[0-9]{1,2})\s*\|\s*([0-9,]+|-)\s*\|\s*([0-9,\.]+|-)\s*\|\s*([0-9,\.]+|-)\s*\|\s*([0-9,\.]+|-)\s*\|\s*([0-9,\.]+)\s*\|\s*([+\-]?[0-9\.]+%?|-|\s)",
            hist_section.group(1)
        )
        for rm in row_matches[:10]:
            detail["history_10d"].append({
                "date": rm[0].strip(),
                "volume": rm[1].strip(),
                "open": rm[2].strip(),
                "low": rm[3].strip(),
                "high": rm[4].strip(),
                "close": float(rm[5].replace(",", "")),
                "change": rm[6].strip()
            })

    return detail

def sync_all_live_nse_data(target_tickers=None) -> dict:
    """Scrape main NSE table and detailed ticker metrics for all tracked companies, saving to disk."""
    os.makedirs(DATA_DIR, exist_ok=True)
    snapshot = scrape_nse_main_table()
    if not snapshot.get("tickers"):
        if os.path.exists(LIVE_MARKET_CACHE):
            with open(LIVE_MARKET_CACHE, "r", encoding="utf-8") as f:
                return json.load(f)
        return snapshot

    if target_tickers is None:
        target_tickers = list(snapshot["tickers"].keys())

    for t in target_tickers:
        if t in EXCLUDED_TICKERS:
            continue
        if t in snapshot["tickers"]:
            det = scrape_ticker_detail(t)
            if det:
                snapshot["tickers"][t]["metrics"] = det.get("metrics", {})
                snapshot["tickers"][t]["performance"] = det.get("performance", {})
                snapshot["tickers"][t]["history_10d"] = det.get("history_10d", [])

    with open(LIVE_MARKET_CACHE, "w", encoding="utf-8") as f:
        json.dump(snapshot, f, indent=2)
    return snapshot

def load_live_nse_snapshot() -> dict:
    """Load cached live NSE snapshot or fetch fresh if missing."""
    if os.path.exists(LIVE_MARKET_CACHE):
        try:
            with open(LIVE_MARKET_CACHE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return sync_all_live_nse_data()

if __name__ == "__main__":
    print("Syncing live NSE market snapshot from afx.kwayisi.org/nse/...")
    snap = sync_all_live_nse_data()
    print(f"Synced {len(snap.get('tickers', {}))} active NSE tickers. NASI: {snap.get('nasi_index')} ({snap.get('nasi_change')}), MCap: {snap.get('market_cap')}")
    for sample in ["SCOM", "EQTY", "KCB", "DTK", "ABSA", "COOP", "NCBA", "SCBK", "SBIC", "IMH", "FMLY", "HFCB", "SKL", "TOTL", "KAPC", "WTK"]:
        if sample in snap.get("tickers", {}):
            t_info = snap["tickers"][sample]
            print(f"  {sample}: KES {t_info['price']} ({t_info['change']:+.2f}, {t_info['change_pct']:+.2f}%) | Vol: {t_info['volume']} | Metrics: {t_info.get('metrics', {})}")
