#!/usr/bin/env python3
"""
NSE 10-Year Seasonality & Calendar Edge Engine (`seasonality_engine.py`)
========================================================================
Quantifies repeating month-by-month NSE price cycles directly from local SQLite
OHLCV history (`C:/users/alex/nse-charting-app/nse_data.db` — 100% offline):
  - Monthly Average Return (%), Median Return (%), Win Rate (% of years green)
  - Best Rally Months & Historical Danger / Ex-Div Dump Months
  - Current-Month & Next-Month Signal Badge:
      * ACCUMULATION_WINDOW (weak/dip now, historically strong next month)
      * SEASONAL_TAILWIND   (currently inside a high-win-rate rally month)
      * SEASONAL_DANGER     (currently inside a historically weak/ex-div month)
      * NEUTRAL
  - Market-Wide Monthly Scanner across all cached NSE equities (Jan–Dec selector)
"""

from __future__ import annotations

import sqlite3
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

CHART_DB_PATH = Path(r"C:\users\alex\nse-charting-app\nse_data.db")
EAT_TZ = timezone(timedelta(hours=3))
MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
EXCLUDED_TICKERS = {"BAMB", "CABL", "TCL", "KQ"}

# In-memory cache keyed by (db_mtime, month_now) so 62-ticker enrichment stays <0.15s
_CACHE: Dict[str, Any] = {"mtime": 0.0, "month": 0, "by_ticker": {}}


def _current_eat_month() -> int:
    return datetime.now(EAT_TZ).month


def _load_all_1d_monthly_returns(db_path: Path = CHART_DB_PATH) -> Dict[str, pd.Series]:
    """Load all cached 1D closes in a single fast SQLite query and compute month-end returns."""
    if not db_path.exists():
        return {}
    try:
        conn = sqlite3.connect(str(db_path), timeout=10.0)
        df = pd.read_sql_query(
            """
            SELECT symbol, timestamp, close
            FROM ohlcv
            WHERE timeframe = '1D'
            ORDER BY symbol ASC, timestamp ASC
            """,
            conn,
        )
        conn.close()
    except Exception as exc:
        print(f"[seasonality_engine SQLite error]: {exc}")
        return {}

    if df.empty:
        return {}

    df["dt"] = pd.to_datetime(df["timestamp"], unit="s")
    out: Dict[str, pd.Series] = {}
    for sym, grp in df.groupby("symbol", sort=False):
        s = grp.set_index("dt")["close"].resample("ME").last().dropna()
        if len(s) < 24:
            continue
        rets = s.pct_change().dropna() * 100.0
        if len(rets) >= 24:
            out[str(sym).upper()] = rets
    return out


def _compute_ticker_profile(sym: str, rets: pd.Series, ref_month: int) -> Dict[str, Any]:
    months_stats: List[Dict[str, Any]] = []
    for mo in range(1, 13):
        sub = rets[rets.index.month == mo]
        if len(sub) == 0:
            months_stats.append(
                {
                    "month": mo,
                    "label": MONTH_NAMES[mo - 1],
                    "avg_pct": 0.0,
                    "median_pct": 0.0,
                    "win_rate_pct": 0.0,
                    "best_pct": 0.0,
                    "worst_pct": 0.0,
                    "samples": 0,
                    "history": [],
                }
            )
            continue
        vals = sub.to_numpy(dtype=float)
        hist_rows = [
            {"year": int(idx.year), "ret_pct": round(float(val), 2)}
            for idx, val in zip(sub.index, vals)
        ]
        months_stats.append(
            {
                "month": mo,
                "label": MONTH_NAMES[mo - 1],
                "avg_pct": round(float(np.mean(vals)), 2),
                "median_pct": round(float(np.median(vals)), 2),
                "win_rate_pct": round(float(np.mean(vals > 0.0) * 100.0), 1),
                "best_pct": round(float(np.max(vals)), 2),
                "worst_pct": round(float(np.min(vals)), 2),
                "samples": int(len(vals)),
                "history": hist_rows[-12:],
            }
        )

    valid = [m for m in months_stats if m["samples"] >= 3]
    best_sorted = sorted(valid, key=lambda m: (m["avg_pct"], m["win_rate_pct"]), reverse=True)
    worst_sorted = sorted(valid, key=lambda m: (m["avg_pct"], m["win_rate_pct"]))

    best_months = [
        {"month": m["month"], "label": m["label"], "avg_pct": m["avg_pct"], "win_rate_pct": m["win_rate_pct"]}
        for m in best_sorted[:3]
        if m["avg_pct"] > 0
    ]
    danger_months = [
        {"month": m["month"], "label": m["label"], "avg_pct": m["avg_pct"], "win_rate_pct": m["win_rate_pct"]}
        for m in worst_sorted[:3]
        if m["avg_pct"] < 0
    ]

    cur_m = months_stats[ref_month - 1]
    next_mo = (ref_month % 12) + 1
    nxt_m = months_stats[next_mo - 1]
    next2_mo = (next_mo % 12) + 1
    nxt2_m = months_stats[next2_mo - 1]

    # Classify current calendar window
    if nxt_m["samples"] >= 3 and nxt_m["avg_pct"] >= 2.5 and nxt_m["win_rate_pct"] >= 58.0 and cur_m["avg_pct"] <= 1.0:
        signal = "ACCUMULATION_WINDOW"
        signal_color = "cyan"
        signal_label = f"ACCUMULATE ({cur_m['label']} dip → {nxt_m['label']} avg {nxt_m['avg_pct']:+.1f}%, {nxt_m['win_rate_pct']:.0f}%W)"
    elif cur_m["samples"] >= 3 and cur_m["avg_pct"] >= 2.5 and cur_m["win_rate_pct"] >= 58.0:
        signal = "SEASONAL_TAILWIND"
        signal_color = "green"
        signal_label = f"TAILWIND ({cur_m['label']} avg {cur_m['avg_pct']:+.1f}%, {cur_m['win_rate_pct']:.0f}%W)"
    elif cur_m["samples"] >= 3 and cur_m["avg_pct"] <= -1.5 and cur_m["win_rate_pct"] <= 38.0:
        signal = "SEASONAL_DANGER"
        signal_color = "red"
        signal_label = f"SEASONAL DANGER ({cur_m['label']} avg {cur_m['avg_pct']:+.1f}%, only {cur_m['win_rate_pct']:.0f}%W)"
    elif nxt_m["samples"] >= 3 and nxt_m["avg_pct"] <= -2.0 and nxt_m["win_rate_pct"] <= 35.0:
        signal = "PRE_DUMP_CAUTION"
        signal_color = "amber"
        signal_label = f"CAUTION NEXT MO ({nxt_m['label']} avg {nxt_m['avg_pct']:+.1f}%, {nxt_m['win_rate_pct']:.0f}%W)"
    else:
        signal = "NEUTRAL"
        signal_color = "slate"
        signal_label = f"NEUTRAL ({cur_m['label']} {cur_m['avg_pct']:+.1f}% | {nxt_m['label']} {nxt_m['avg_pct']:+.1f}%)"

    # Find best 1-month dip -> rally pair across the entire calendar year
    best_pair = None
    best_pair_score = -999.0
    for mo in range(1, 13):
        m_buy = months_stats[mo - 1]
        m_sell = months_stats[mo % 12]
        if m_buy["samples"] >= 3 and m_sell["samples"] >= 3:
            # Prefer buying in a weak/flat month right before a high-win-rate rally month
            pair_sc = m_sell["avg_pct"] + (m_sell["win_rate_pct"] - 50.0) * 0.12 - min(m_buy["avg_pct"], 0.0) * 0.4
            if pair_sc > best_pair_score:
                best_pair_score = pair_sc
                best_pair = {
                    "buy_month": m_buy["label"],
                    "buy_avg_pct": m_buy["avg_pct"],
                    "rally_month": m_sell["label"],
                    "rally_avg_pct": m_sell["avg_pct"],
                    "rally_win_rate_pct": m_sell["win_rate_pct"],
                }

    return {
        "available": True,
        "ticker": sym,
        "years_span": f"{int(rets.index[0].year)}–{int(rets.index[-1].year)}",
        "total_months": int(len(rets)),
        "ref_month": ref_month,
        "ref_month_label": MONTH_NAMES[ref_month - 1],
        "next_month_label": MONTH_NAMES[next_mo - 1],
        "next2_month_label": MONTH_NAMES[next2_mo - 1],
        "current_month": cur_m,
        "next_month": nxt_m,
        "next2_month": nxt2_m,
        "signal": signal,
        "signal_color": signal_color,
        "signal_label": signal_label,
        "best_months": best_months,
        "danger_months": danger_months,
        "best_calendar_play": best_pair,
        "months": months_stats,
    }


def _ensure_cache(ref_month: Optional[int] = None) -> Dict[str, Dict[str, Any]]:
    mo = int(ref_month or _current_eat_month())
    mtime = CHART_DB_PATH.stat().st_mtime if CHART_DB_PATH.exists() else 0.0
    if _CACHE["by_ticker"] and _CACHE["mtime"] == mtime and _CACHE["month"] == mo:
        return _CACHE["by_ticker"]

    all_rets = _load_all_1d_monthly_returns(CHART_DB_PATH)
    profiles: Dict[str, Dict[str, Any]] = {}
    for sym, rets in all_rets.items():
        profiles[sym] = _compute_ticker_profile(sym, rets, mo)
    # Alias HFCK -> HFCB if present
    if "HFCB" in profiles and "HFCK" not in profiles:
        h = dict(profiles["HFCB"])
        h["ticker"] = "HFCK"
        profiles["HFCK"] = h

    _CACHE["mtime"] = mtime
    _CACHE["month"] = mo
    _CACHE["by_ticker"] = profiles
    return profiles


def get_ticker_seasonality(ticker: str, ref_month: Optional[int] = None) -> Dict[str, Any]:
    sym = ticker.strip().upper()
    lookup = "HFCB" if sym == "HFCK" else sym
    profiles = _ensure_cache(ref_month=ref_month)
    prof = profiles.get(sym) or profiles.get(lookup)
    if prof:
        return prof
    mo = int(ref_month or _current_eat_month())
    return {
        "available": False,
        "ticker": sym,
        "years_span": "N/A",
        "total_months": 0,
        "ref_month": mo,
        "ref_month_label": MONTH_NAMES[mo - 1],
        "next_month_label": MONTH_NAMES[mo % 12],
        "signal": "NO_HISTORY",
        "signal_color": "slate",
        "signal_label": "Insufficient multi-year history (<24 months)",
        "best_months": [],
        "danger_months": [],
        "best_calendar_play": None,
        "months": [],
    }


def scan_nse_seasonality_for_month(
    month: Optional[int] = None,
    companies_meta: Optional[Dict[str, Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """
    Scan ALL cached NSE equities for a target month (1..12, default current month)
    and return:
      - `accumulation_setups`: historically weak/flat in `month`, strong rally in `month + 1`
      - `strong_this_month`: highest win-rate & average return in `month`
      - `danger_this_month`: worst historical dump/ex-div traps in `month`
      - `all_rows`: full sortable table across all cached NSE stocks
    """
    mo = int(month) if (month and 1 <= int(month) <= 12) else _current_eat_month()
    next_mo = (mo % 12) + 1
    profiles = _ensure_cache(ref_month=mo)

    rows: List[Dict[str, Any]] = []
    seen = set()
    for sym, prof in profiles.items():
        if sym in EXCLUDED_TICKERS:
            continue
        if sym == "HFCB" and "HFCK" in profiles:
            continue
        if sym in seen or not prof.get("available"):
            continue
        seen.add(sym)

        cur_m = prof["months"][mo - 1]
        nxt_m = prof["months"][next_mo - 1]
        if cur_m["samples"] < 3:
            continue

        meta = (companies_meta or {}).get(sym) or {}
        rows.append(
            {
                "ticker": sym,
                "name": meta.get("name", sym),
                "sector": meta.get("sector", "NSE"),
                "price_kes": meta.get("price_kes"),
                "years_span": prof["years_span"],
                "cur_month": cur_m["label"],
                "cur_avg_pct": cur_m["avg_pct"],
                "cur_median_pct": cur_m["median_pct"],
                "cur_win_rate_pct": cur_m["win_rate_pct"],
                "cur_samples": cur_m["samples"],
                "next_month": nxt_m["label"],
                "next_avg_pct": nxt_m["avg_pct"],
                "next_win_rate_pct": nxt_m["win_rate_pct"],
                "signal": prof["signal"],
                "signal_color": prof["signal_color"],
                "signal_label": prof["signal_label"],
                "best_calendar_play": prof.get("best_calendar_play"),
            }
        )

    strong_this = sorted(
        [r for r in rows if r["cur_median_pct"] >= 1.2 and r["cur_win_rate_pct"] >= 58.0],
        key=lambda r: (r["cur_win_rate_pct"] * 0.14 + r["cur_median_pct"]),
        reverse=True,
    )[:12]

    accumulation = sorted(
        [r for r in rows if r["next_avg_pct"] >= 2.0 and r["next_win_rate_pct"] >= 55.0 and r["cur_median_pct"] <= 1.5],
        key=lambda r: (min(r["next_avg_pct"], 25.0) + (r["next_win_rate_pct"] - 50.0) * 0.14 - min(r["cur_median_pct"], 0.0) * 0.3),
        reverse=True,
    )[:12]

    danger_this = sorted(
        [r for r in rows if r["cur_avg_pct"] <= -1.0 and r["cur_win_rate_pct"] <= 42.0],
        key=lambda r: (r["cur_median_pct"], r["cur_win_rate_pct"]),
    )[:12]

    rows.sort(key=lambda r: (r["cur_median_pct"], r["cur_win_rate_pct"]), reverse=True)

    return {
        "month": mo,
        "month_label": MONTH_NAMES[mo - 1],
        "next_month": next_mo,
        "next_month_label": MONTH_NAMES[next_mo - 1],
        "total_scanned": len(rows),
        "strong_this_month": strong_this,
        "accumulation_setups": accumulation,
        "danger_this_month": danger_this,
        "all_rows": rows,
    }


SPECULATIVE_PENNY_TICKERS = {"UCHM", "HAFR", "KURV", "EVRD", "SGL", "NBV", "UMME"}


def build_monthly_accumulation_radar(
    companies: Dict[str, Dict[str, Any]],
    include_speculative: bool = False,
) -> Dict[str, Any]:
    """
    Reads the PC's live system/CMOS clock (EAT) to automatically rank the best NSE stocks
    to accumulate in the CURRENT calendar month by combining:
      1. 10-Yr Calendar Seasonality (this month's dip/base -> next 1-2 months' high-win-rate rally)
      2. Technical Structure & AOI Buy Zone from `nse-charting-app`
      3. Fundamental EDGE score & Dividend Yield (filtering out distressed penny traps by default)
    """
    now_eat = datetime.now(EAT_TZ)
    cur_mo = now_eat.month
    next_mo = (cur_mo % 12) + 1
    next2_mo = (next_mo % 12) + 1

    profiles = _ensure_cache(ref_month=cur_mo)

    prime_picks: List[Dict[str, Any]] = []
    watch_2h_picks: List[Dict[str, Any]] = []
    avoid_list: List[Dict[str, Any]] = []

    for sym, comp in sorted(companies.items()):
        if sym in EXCLUDED_TICKERS:
            continue
        is_spec = sym in SPECULATIVE_PENNY_TICKERS
        if is_spec and not include_speculative:
            continue

        prof = profiles.get(sym) or profiles.get("HFCB" if sym == "HFCK" else sym)
        if not prof or not prof.get("available"):
            continue
        months = prof.get("months") or []
        if len(months) < 12:
            continue

        m_cur = months[cur_mo - 1]
        m_nxt = months[next_mo - 1]
        m_nxt2 = months[next2_mo - 1]
        if m_cur["samples"] < 3 or m_nxt["samples"] < 3:
            continue

        fm = comp.get("forensic_metrics") or {}
        tech = comp.get("technical") or {}
        tp = tech.get("trade_plan") or {}
        alpha = int(fm.get("alpha_score") or 50)
        div_yld = float(fm.get("div_yield_pct") or 0.0)
        tech_sc = float(tech.get("score") or 0.0)
        spot = float(comp.get("price_kes") or 0.0)
        target = float(comp.get("fair_value_kes") or spot)
        upside = float(fm.get("upside_to_fair_value_pct") or 0.0)

        # Forward 2-month seasonal runway (next month weighted 70%, month+2 weighted 30%)
        fwd_avg = round(0.70 * min(m_nxt["avg_pct"], 20.0) + 0.30 * min(m_nxt2["avg_pct"], 20.0), 2)
        fwd_wr = round(0.70 * m_nxt["win_rate_pct"] + 0.30 * m_nxt2["win_rate_pct"], 1)

        # Track seasonal danger stocks to avoid right now
        if m_cur["avg_pct"] <= -1.5 and m_cur["win_rate_pct"] <= 38.0 and m_nxt["avg_pct"] <= 1.0:
            avoid_list.append({
                "ticker": sym,
                "name": comp.get("name", sym),
                "sector": comp.get("sector", ""),
                "price_kes": round(spot, 2),
                "cur_avg_pct": m_cur["avg_pct"],
                "cur_win_rate_pct": m_cur["win_rate_pct"],
                "next_avg_pct": m_nxt["avg_pct"],
                "next_win_rate_pct": m_nxt["win_rate_pct"],
                "tech_score": round(tech_sc, 1),
                "reason": (
                    f"Historically drops in {m_cur['label']} ({m_cur['avg_pct']:+.1f}%, only {m_cur['win_rate_pct']:.0f}%W) "
                    f"with weak {m_nxt['label']} follow-through ({m_nxt['avg_pct']:+.1f}%)."
                ),
            })

        # Score 1: Calendar Seasonality Edge (0–45 pts)
        # Rewards strong next-month rally + high win rate + current-month discount/base
        dip_bonus = 6.0 if (-4.0 <= m_cur["median_pct"] <= 1.2) else (2.0 if m_cur["median_pct"] > 1.2 else 0.0)
        seas_pts = max(0.0, min(45.0, (fwd_avg * 4.2) + max(0.0, (fwd_wr - 42.0) * 0.65) + dip_bonus))

        # Score 2: Technical Structure & AOI Alignment (0–30 pts)
        if tech_sc >= 5.0:
            tech_pts = 28.0
        elif tech_sc >= 2.0:
            tech_pts = 24.0
        elif tech_sc >= 0.0:
            tech_pts = 18.0
        elif tech_sc >= -2.5:
            tech_pts = 11.0
        else:
            tech_pts = 4.0
        if tp.get("action") in ("BUY_NOW_AT_AOI", "PULLBACK_TO_AOI"):
            tech_pts = min(30.0, tech_pts + 4.0)

        # Score 3: Fundamental EDGE & Dividend Cushion (0–25 pts)
        fund_pts = max(0.0, min(25.0, (alpha * 0.18) + min(9.0, div_yld * 0.9)))

        acc_score = int(round(min(99.0, max(1.0, seas_pts + tech_pts + fund_pts))))

        # Only include candidates with positive forward seasonal runway (next month OR 2-month avg > +1.0% & >= 50%W)
        if not ((m_nxt["avg_pct"] >= 1.2 and m_nxt["win_rate_pct"] >= 50.0) or (fwd_avg >= 1.5 and fwd_wr >= 55.0)):
            continue

        # Human-readable rationale
        reasons: List[str] = []
        if m_cur["median_pct"] <= 0.5 and m_nxt["avg_pct"] >= 2.0:
            reasons.append(
                f"{m_cur['label']} dip/base ({m_cur['median_pct']:+.1f}% med) ahead of strong {m_nxt['label']} ({m_nxt['avg_pct']:+.1f}%, {m_nxt['win_rate_pct']:.0f}%W)"
            )
        else:
            reasons.append(
                f"Strong {m_nxt['label']}–{m_nxt2['label']} runway ({m_nxt['label']} {m_nxt['avg_pct']:+.1f}% / {m_nxt['win_rate_pct']:.0f}%W; {m_nxt2['label']} {m_nxt2['avg_pct']:+.1f}%)"
            )
        if div_yld >= 5.0:
            reasons.append(f"{div_yld:.1f}% dividend yield cushion")
        if tp.get("buy_low") and tp.get("buy_high"):
            reasons.append(f"AOI Buy Zone KES {tp['buy_low']:.2f}–{tp['buy_high']:.2f}")
        elif tech_sc >= 2.0:
            reasons.append(f"Bullish 5-TF Tech ({tech_sc:+.1f})")
        elif tech_sc < 0:
            reasons.append(f"Wait for 2H bullish flip (Tech {tech_sc:+.1f})")

        tf_states = tech.get("tf_states") or {}
        d1_struct = (tf_states.get("1D") or {}).get("structure", "")
        h2_state = tf_states.get("2H") or {}
        h4_state = tf_states.get("4H") or {}
        all4_bull = all(
            (tf_states.get(code) or {}).get("structure") == "BULLISH"
            for code in ("1W", "1D", "4H", "2H")
        )

        # Build compact 4-TF AOI map so we NEVER tell the user to buy below 2H/4H AOI!
        aoi_stack = {}
        for code in ("1W", "1D", "4H", "2H"):
            a_info = (tf_states.get(code) or {}).get("aoi")
            if a_info and a_info.get("aoi_price") is not None:
                aoi_stack[code] = {
                    "price": round(float(a_info["aoi_price"]), 2),
                    "low": round(float(a_info["zone_low"]), 2),
                    "high": round(float(a_info["zone_high"]), 2),
                }

        plan_action = str(tp.get("action") or "")
        buy_lo = tp.get("buy_low")
        buy_hi = tp.get("buy_high")
        brk_trig = tp.get("breakout_trigger")
        eff_stop = tp.get("stop_loss")

        # When 2H is BULLISH with its own 2H AOI, anchor the execution Buy Zone to 2H AOI
        # (never drop below the 2H AOI down to a stale/lower 1D AOI!)
        h2_aoi = aoi_stack.get("2H")
        if h2_state.get("structure") == "BULLISH" and h2_aoi and h2_aoi["low"] <= spot * 1.015:
            buy_lo = h2_aoi["low"]
            buy_hi = h2_aoi["high"]
            zone_tf_tag = "2H AOI"
            if h2_state.get("key_low") is not None:
                eff_stop = round(float(h2_state["key_low"]) * 0.985, 2)
        else:
            zone_tf_tag = "1D AOI"

        # Track exactly which of the 4 timeframes (1W, 1D, 4H, 2H) are NOT bullish yet
        missing_bull_tfs: List[str] = []
        for code in ("1W", "1D", "4H", "2H"):
            st_c = (tf_states.get(code) or {}).get("structure")
            if st_c != "BULLISH":
                missing_bull_tfs.append(f"{code}({st_c or 'NO DATA'})")

        # Strict Tier-1 Rule: ALL 4 timeframes (1W + 1D + 4H + 2H) MUST be BULLISH,
        # with a valid 2H/1D AOI buy zone at/below spot and Target strictly above entry!
        chart_ready = (
            all4_bull
            and tech_sc >= 2.0
            and plan_action in ("BUY_NOW", "BUY_PULLBACK", "BUY_RANGE")
            and buy_lo is not None
            and buy_hi is not None
            and float(buy_lo) <= spot * 1.015
        )

        if chart_ready:
            buy_zone_label = f"{zone_tf_tag}: KES {float(buy_lo):.2f} – {float(buy_hi):.2f}"
            eff_target = max(target, float(tp.get("target_1") or 0.0))
            if eff_target <= float(buy_hi):
                eff_target = round(float(buy_hi) * 1.10, 2)
        elif plan_action == "WAIT_BEARISH" and brk_trig is not None:
            buy_zone_label = f"Wait for 1D CHoCH > {float(brk_trig):.2f}"
            eff_target = None
        elif missing_bull_tfs:
            buy_zone_label = f"Need Bullish: {', '.join(missing_bull_tfs)}"
            eff_target = target if target > spot else None
        elif buy_lo is not None and float(buy_lo) > spot * 1.015:
            buy_zone_label = f"Wait for Reclaim > {float(buy_lo):.2f}"
            eff_target = max(target, float(tp.get("target_1") or 0.0))
            if eff_target <= float(buy_lo):
                eff_target = None
        else:
            buy_zone_label = f"Wait for 2H/1D Flip" + (f" (> {float(brk_trig):.2f})" if brk_trig else "")
            eff_target = target if target > spot else None

        eff_upside = round(((eff_target - spot) / spot) * 100.0, 1) if (eff_target and spot > 0) else None

        entry = {
            "ticker": sym,
            "name": comp.get("name", sym),
            "sector": comp.get("sector", ""),
            "price_kes": round(spot, 2),
            "target_kes": round(eff_target, 2) if eff_target is not None else None,
            "upside_pct": eff_upside,
            "accumulation_score": acc_score,
            "alpha_score": alpha,
            "div_yield_pct": round(div_yld, 2),
            "tech_score": round(tech_sc, 1),
            "tech_signal": tech.get("signal", "--"),
            "plan_action": plan_action or "WAIT",
            "all4_bullish": all4_bull,
            "buy_zone": buy_zone_label,
            "aoi_stack": aoi_stack,
            "stop_loss": eff_stop,
            "years_span": prof["years_span"],
            "cur_month": m_cur["label"],
            "cur_avg_pct": m_cur["avg_pct"],
            "cur_median_pct": m_cur["median_pct"],
            "cur_win_rate_pct": m_cur["win_rate_pct"],
            "next_month": m_nxt["label"],
            "next_avg_pct": m_nxt["avg_pct"],
            "next_win_rate_pct": m_nxt["win_rate_pct"],
            "next2_month": m_nxt2["label"],
            "next2_avg_pct": m_nxt2["avg_pct"],
            "next2_win_rate_pct": m_nxt2["win_rate_pct"],
            "catalyst": (comp.get("catalyst_calendar") or {}).get("book_closure_est", ""),
            "reason": " • ".join(reasons),
            "is_speculative": is_spec,
        }

        if chart_ready and acc_score >= 52:
            prime_picks.append(entry)
        else:
            watch_2h_picks.append(entry)

    prime_picks.sort(key=lambda x: (x["all4_bullish"], x["accumulation_score"], x["next_win_rate_pct"]), reverse=True)
    watch_2h_picks.sort(key=lambda x: (x["accumulation_score"], x["next_avg_pct"]), reverse=True)
    avoid_list.sort(key=lambda x: (x["cur_avg_pct"], x["cur_win_rate_pct"]))

    return {
        "cmos_datetime": now_eat.strftime("%A, %d %B %Y • %H:%M:%S EAT"),
        "cmos_date": now_eat.strftime("%Y-%m-%d"),
        "current_month": cur_mo,
        "current_month_label": MONTH_NAMES[cur_mo - 1],
        "next_month_label": MONTH_NAMES[next_mo - 1],
        "next2_month_label": MONTH_NAMES[next2_mo - 1],
        "include_speculative": include_speculative,
        "prime_picks": prime_picks[:12],
        "watch_2h_picks": watch_2h_picks[:15],
        "avoid_this_month": avoid_list[:10],
    }


if __name__ == "__main__":
    scan = scan_nse_seasonality_for_month()
    print(f"Scanned {scan['total_scanned']} NSE tickers for {scan['month_label']} (next: {scan['next_month_label']})")
    print("Top Accumulation Setups (Dip now -> Rally next month):")
    for r in scan["accumulation_setups"][:6]:
        print(f"  {r['ticker']:5s} | {r['cur_month']} {r['cur_avg_pct']:+5.1f}% ({r['cur_win_rate_pct']:4.0f}%W) -> {r['next_month']} {r['next_avg_pct']:+5.1f}% ({r['next_win_rate_pct']:4.0f}%W)")
    print("Top Strong This Month:")
    for r in scan["strong_this_month"][:6]:
        print(f"  {r['ticker']:5s} | {r['cur_month']} {r['cur_avg_pct']:+5.1f}% ({r['cur_win_rate_pct']:4.0f}%W)")
    print("Seasonal Danger This Month:")
    for r in scan["danger_this_month"][:6]:
        print(f"  {r['ticker']:5s} | {r['cur_month']} {r['cur_avg_pct']:+5.1f}% ({r['cur_win_rate_pct']:4.0f}%W)")
