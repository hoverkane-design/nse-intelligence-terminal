import os
import re
import ssl
import json
import time
import subprocess
import urllib.request
from datetime import datetime

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
LIVE_MARKET_CACHE = os.path.join(DATA_DIR, "live_nse_market_snapshot.json")

EXCLUDED_TICKERS = {"BAMB", "CABL", "TCL", "KQ"}
# Auto-refresh cached snapshot when older than 180 seconds
SNAPSHOT_TTL_SEC = 180
# Refresh official NASI index from AFX at most every 10 minutes
NASI_REFRESH_TTL_SEC = 600
# Brief offline cooldown so repeated page loads don't stall waiting for DNS/socket timeouts
_OFFLINE_COOLDOWN_SEC = 45
_LAST_SYNC_FAIL_EPOCH = 0.0


def curl_get(url: str, timeout: int = 15) -> str:
    """Fetch URL using Windows curl.exe (with urllib fallback)."""
    try:
        cmd = [
            "curl.exe", "-s", "-L", "--max-time", str(timeout),
            "-A", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
            url,
        ]
        res = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000),
        )
        if res.stdout:
            return res.stdout
    except Exception:
        pass
    try:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126.0.0.0 Safari/537.36"},
        )
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            return resp.read().decode("utf-8", errors="ignore")
    except Exception as e:
        print(f"[curl_get error] {url}: {e}")
        return ""


def _load_existing_cache() -> dict:
    if os.path.exists(LIVE_MARKET_CACHE):
        try:
            with open(LIVE_MARKET_CACHE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}


def scrape_tradingview_nse() -> dict:
    """
    Fetch live real-time NSEKE equity prices, change, volume, P/E, EPS, dividend yield,
    and market capitalization for all NSE stocks via TradingView's public Kenya scanner API (<0.5s).
    """
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    payload = json.dumps({
        "filter": [{"left": "exchange", "operation": "equal", "right": "NSEKE"}],
        "columns": [
            "name",
            "description",
            "close",
            "change",
            "change_abs",
            "volume",
            "open",
            "high",
            "low",
            "market_cap_basic",
            "price_earnings_ttm",
            "earnings_per_share_basic_ttm",
            "dividends_yield_current",
            "Perf.W",
            "Perf.1M",
            "Perf.3M",
            "Perf.6M",
            "Perf.Y",
            "Perf.YTD",
        ],
        "sort": {"sortBy": "market_cap_basic", "sortOrder": "desc"},
        "range": [0, 120],
    }).encode("utf-8")

    try:
        req = urllib.request.Request(
            "https://scanner.tradingview.com/kenya/scan",
            data=payload,
            headers={
                "Content-Type": "application/json",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126.0.0.0 Safari/537.36",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=12, context=ctx) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        print(f"[TradingView NSEKE scan error]: {exc}")
        return {}

    rows = raw.get("data") or []
    if not rows:
        return {}

    prev_cache = _load_existing_cache()
    prev_tickers = prev_cache.get("tickers", {})

    result = {
        "scraped_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S EAT"),
        "scraped_epoch": time.time(),
        "source": "TradingView Live NSEKE Exchange Feed",
        "nasi_index": prev_cache.get("nasi_index"),
        "nasi_base_index": prev_cache.get("nasi_base_index") or prev_cache.get("nasi_index"),
        "nasi_fetched_epoch": prev_cache.get("nasi_fetched_epoch", 0.0),
        "nasi_change": prev_cache.get("nasi_change"),
        "nasi_ytd": prev_cache.get("nasi_ytd"),
        "market_cap": None,
        "tickers": {},
    }

    total_mcap = 0.0
    weighted_chg_num = 0.0
    weighted_chg_den = 0.0

    for row in rows:
        d = row.get("d") or []
        if len(d) < 13:
            continue
        ticker = str(d[0] or "").upper().strip()
        if not ticker or ticker in EXCLUDED_TICKERS:
            continue
        close_val = d[2]
        if close_val is None or float(close_val) <= 0:
            continue

        price = round(float(close_val), 2)
        chg_pct = round(float(d[3]), 2) if d[3] is not None else 0.0
        chg_abs = round(float(d[4]), 2) if d[4] is not None else 0.0
        vol = int(d[5]) if d[5] is not None else 0
        open_p = round(float(d[6]), 2) if d[6] is not None else None
        high_p = round(float(d[7]), 2) if d[7] is not None else None
        low_p = round(float(d[8]), 2) if d[8] is not None else None
        mcap = float(d[9]) if d[9] is not None else 0.0
        pe = round(float(d[10]), 2) if d[10] is not None else None
        eps = round(float(d[11]), 4) if d[11] is not None else None
        dy = round(float(d[12]), 2) if d[12] is not None else None

        if mcap > 0:
            total_mcap += mcap
            weighted_chg_num += mcap * chg_pct
            weighted_chg_den += mcap

        prev_close = round(price - chg_abs, 2)
        old_entry = prev_tickers.get(ticker, {})
        metrics = dict(old_entry.get("metrics") or {})
        if open_p is not None:
            metrics["open"] = f"{open_p:,.2f}"
        if low_p is not None and high_p is not None:
            metrics["low_high"] = f"{low_p:,.2f} / {high_p:,.2f}"
        if pe is not None and pe > 0:
            metrics["pe_ratio"] = f"{pe:.2f}"
        if eps is not None:
            metrics["eps"] = f"{eps:.4f}"
        if dy is not None and dy > 0:
            metrics["div_yield"] = f"{dy:.2f}%"
            metrics["dps"] = f"{round(price * dy / 100.0, 2):.2f}"
        if mcap > 0:
            if mcap >= 1e9:
                metrics["market_cap"] = f"KES {mcap / 1e9:.2f}B"
            else:
                metrics["market_cap"] = f"KES {mcap / 1e6:.1f}M"

        perf = {}
        perf_keys = [("1WK", 13), ("4WK", 14), ("3MO", 15), ("6MO", 16), ("1YR", 17), ("YTD", 18)]
        for pk, idx in perf_keys:
            if idx < len(d) and d[idx] is not None:
                perf[pk] = f"{float(d[idx]):+.2f}%"

        result["tickers"][ticker] = {
            "ticker": ticker,
            "slug": ticker.lower(),
            "name": str(d[1] or old_entry.get("name") or ticker).strip(),
            "volume": vol,
            "price": price,
            "change": chg_abs,
            "change_pct": chg_pct,
            "prev_close": prev_close,
            "metrics": metrics,
            "performance": perf or old_entry.get("performance", {}),
            "history_10d": old_entry.get("history_10d", []),
        }

    # Compute live NSE total market cap & cap-weighted move as fallback until official NASI refresh
    if total_mcap > 0:
        result["market_cap"] = f"KES {total_mcap / 1e12:.2f}Tr"
    if weighted_chg_den > 0:
        mkt_chg_pct = weighted_chg_num / weighted_chg_den
        result["nasi_change"] = f"{mkt_chg_pct:+.2f}%"
        base_nasi = float(result.get("nasi_base_index") or prev_cache.get("nasi_index") or 231.74)
        if not result.get("nasi_index"):
            result["nasi_index"] = round(base_nasi * (1.0 + mkt_chg_pct / 100.0), 2)

    return result


def fetch_official_nasi(timeout: int = 5) -> dict:
    """Fetch official NASI index, daily change, YTD, and market cap from afx.kwayisi.org/nse/."""
    html = curl_get("https://afx.kwayisi.org/nse/", timeout=timeout)
    if not html:
        return {}
    m_nasi = re.search(
        r"NASI Index.*?<tbody[^>]*><tr><td>([0-9,\.]+)\s*<span[^>]*>\(([^)]+)\)</span><td[^>]*>([^<]+)<td>(KES\s*[0-9\.]+Tr)",
        html,
        re.I | re.S,
    )
    if not m_nasi:
        return {}
    try:
        nasi_val = float(m_nasi.group(1).replace(",", ""))
        return {
            "nasi_index": round(nasi_val, 2),
            "nasi_base_index": round(nasi_val, 2),
            "nasi_change": m_nasi.group(2).strip(),
            "nasi_ytd": m_nasi.group(3).strip(),
            "market_cap": m_nasi.group(4).strip(),
            "nasi_fetched_epoch": time.time(),
        }
    except Exception:
        return {}


def scrape_nse_main_table() -> dict:
    """Fallback/enrichment scraper for afx.kwayisi.org/nse/ (for official NASI index & table)."""
    html = curl_get("https://afx.kwayisi.org/nse/", timeout=8)
    if not html:
        return {}

    result = {
        "scraped_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S EAT"),
        "scraped_epoch": time.time(),
        "source": "https://afx.kwayisi.org/nse/",
        "nasi_index": None,
        "nasi_change": None,
        "market_cap": None,
        "tickers": {},
    }

    m_nasi = re.search(
        r"NASI Index.*?<tbody[^>]*><tr><td>([0-9,\.]+)\s*<span[^>]*>\(([^)]+)\)</span><td[^>]*>([^<]+)<td>(KES\s*[0-9\.]+Tr)",
        html,
        re.I | re.S,
    )
    if m_nasi:
        result["nasi_index"] = float(m_nasi.group(1).replace(",", ""))
        result["nasi_change"] = m_nasi.group(2).strip()
        result["nasi_ytd"] = m_nasi.group(3).strip()
        result["market_cap"] = m_nasi.group(4).strip()

    row_pattern = re.compile(
        r'<tr([^>]*)><td><a[^>]+href=["\']?https://afx\.kwayisi\.org/nse/([a-z0-9\-]+)\.html["\']?[^>]*>([A-Z0-9\-]+)</a>'
        r'<td><a[^>]*>([^<]+)</a>'
        r'<td[^>]*>([0-9,]*)'
        r'<td[^>]*>([0-9,]+\.[0-9]+)'
        r'<td[^>]*>([+\-]?[0-9\.]*)',
        re.I,
    )
    for m in row_pattern.finditer(html):
        tr_attr, slug, ticker, name, vol_str, price_str, chg_str = m.groups()
        ticker = ticker.upper().strip()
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
            "prev_close": prev_close,
        }
    return result


def sync_all_live_nse_data(target_tickers=None, force_nasi: bool = False) -> dict:
    """
    Fast live NSE market sync (<1s):
      1. Pulls real-time NSEKE prices, change, volume, P/E, EPS, yield, and performance via TradingView Kenya Scanner.
      2. Refreshes official NASI index from AFX when stale (>10 min) or forced (5s timeout).
      3. Saves fresh snapshot to `data/live_nse_market_snapshot.json`.
    """
    global _LAST_SYNC_FAIL_EPOCH
    os.makedirs(DATA_DIR, exist_ok=True)
    snapshot = scrape_tradingview_nse()

    # Fallback to AFX if TradingView ever fails
    if not snapshot.get("tickers"):
        snapshot = scrape_nse_main_table()
        if snapshot.get("nasi_index"):
            snapshot["nasi_base_index"] = snapshot["nasi_index"]
            snapshot["nasi_fetched_epoch"] = time.time()
    else:
        # Enrich with official NASI index from AFX if missing or older than NASI_REFRESH_TTL_SEC
        last_nasi_ts = float(snapshot.get("nasi_fetched_epoch") or 0.0)
        if force_nasi or not snapshot.get("nasi_index") or (time.time() - last_nasi_ts) >= NASI_REFRESH_TTL_SEC:
            nasi_info = fetch_official_nasi(timeout=8)
            if nasi_info.get("nasi_index"):
                snapshot["nasi_index"] = nasi_info["nasi_index"]
                snapshot["nasi_base_index"] = nasi_info["nasi_base_index"]
                snapshot["nasi_fetched_epoch"] = nasi_info["nasi_fetched_epoch"]
                if nasi_info.get("nasi_change"):
                    snapshot["nasi_change"] = nasi_info["nasi_change"]
                if nasi_info.get("nasi_ytd"):
                    snapshot["nasi_ytd"] = nasi_info["nasi_ytd"]
                if not snapshot.get("market_cap") and nasi_info.get("market_cap"):
                    snapshot["market_cap"] = nasi_info["market_cap"]

    if not snapshot.get("tickers"):
        _LAST_SYNC_FAIL_EPOCH = time.time()
        cached = _load_existing_cache()
        if cached:
            return cached
        return snapshot

    _LAST_SYNC_FAIL_EPOCH = 0.0
    with open(LIVE_MARKET_CACHE, "w", encoding="utf-8") as f:
        json.dump(snapshot, f, indent=2)
    return snapshot


def load_live_nse_snapshot(force: bool = False) -> dict:
    """Load cached live NSE snapshot, auto-refreshing if missing or older than SNAPSHOT_TTL_SEC."""
    if not force and os.path.exists(LIVE_MARKET_CACHE):
        try:
            age = time.time() - os.path.getmtime(LIVE_MARKET_CACHE)
            cached = _load_existing_cache()
            if cached.get("tickers"):
                if age < SNAPSHOT_TTL_SEC:
                    return cached
                if _LAST_SYNC_FAIL_EPOCH and (time.time() - _LAST_SYNC_FAIL_EPOCH) < _OFFLINE_COOLDOWN_SEC:
                    return cached
        except Exception:
            pass
    return sync_all_live_nse_data()


if __name__ == "__main__":
    print("Syncing live NSE market snapshot from TradingView NSEKE feed...")
    snap = sync_all_live_nse_data()
    print(
        f"Synced {len(snap.get('tickers', {}))} active NSE tickers at {snap.get('scraped_at')} | "
        f"NASI: {snap.get('nasi_index')} ({snap.get('nasi_change')}), MCap: {snap.get('market_cap')}"
    )
    for sample in ["SCOM", "EQTY", "KCB", "COOP", "ABSA", "PORT", "BOC", "UNGA", "CRWN", "CGEN", "TPSE", "SGL"]:
        if sample in snap.get("tickers", {}):
            t_info = snap["tickers"][sample]
            print(
                f"  {sample:5s}: KES {t_info['price']:6.2f} ({t_info['change']:+.2f}, {t_info['change_pct']:+.2f}%) "
                f"| Vol: {t_info['volume']:,}"
            )
