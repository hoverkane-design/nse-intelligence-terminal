#!/usr/bin/env python3
"""
Technical Bridge: Connects `nse-intelligence-terminal` directly to `nse-charting-app`
======================================================================================
1. Reads cached multi-timeframe OHLCV bars (`1W`, `1D`, `4H`, `2H`, `1H`) from
   `C:/users/alex/nse-charting-app/nse_data.db` (read-only).
2. Computes the Top-Down Nested-Fractal 5-Timeframe Market Structure score (`-8.0` to `+8.0`)
   and strict `|score| > 5.0` BUY/SELL signal alongside RSI(14) and structural levels.
3. Estimates a Strategy-Based Target Price (both UPSIDE and DOWNSIDE) directly from
   `strategy.py` swing structure (1D/1W BOS High, BOS Low, HL/LH Invalidation, Range Midpoint).
4. Supports 1-click launch of the desktop `nse-charting-app` directly on any selected NSE ticker.
"""

from __future__ import annotations

import os
import sqlite3
import subprocess
import sys
import types
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, Optional

import pandas as pd

EAT_TZ = timezone(timedelta(hours=3))

CHART_APP_DIR = Path(r"C:\users\alex\nse-charting-app")
CHART_DB_PATH = CHART_APP_DIR / "nse_data.db"
CHART_PYTHONW = CHART_APP_DIR / ".venv" / "Scripts" / "pythonw.exe"
CHART_PYTHON = CHART_APP_DIR / ".venv" / "Scripts" / "python.exe"
CHART_LAUNCHER_SCRIPT = CHART_APP_DIR / "launch_desktop.pyw"
CHART_APP_SCRIPT = CHART_APP_DIR / "app.py"

_BRIDGE_READY = False
_LOADER = None
_SCORE_FN = None
_ANALYZE_FN = None
_BUY_PLAN_FN = None
_INTERPRETER_CLS = None
_TF_ORDER = None
_RSI_FN = None
_TF_MAP = None


class _SQLiteOHLCVLoader:
    """Lightweight read-only loader matching `NSEDataLoader.load_cached()` with zero tvDatafeed dependency."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)

    def load_cached(self, symbol: str, timeframe: str) -> pd.DataFrame:
        sym = symbol.strip().upper()
        try:
            conn = sqlite3.connect(str(self.db_path), timeout=10.0)
            df = pd.read_sql_query(
                """
                SELECT timestamp, open, high, low, close, volume
                FROM ohlcv
                WHERE symbol = ? AND timeframe = ?
                ORDER BY timestamp ASC
                """,
                conn,
                params=(sym, timeframe),
            )
            conn.close()
        except Exception:
            return pd.DataFrame()
        if df.empty:
            return df
        df["time"] = pd.to_datetime(df["timestamp"], unit="s")
        return df


def _init_bridge() -> bool:
    global _BRIDGE_READY, _LOADER, _SCORE_FN, _ANALYZE_FN, _BUY_PLAN_FN, _INTERPRETER_CLS, _TF_ORDER, _RSI_FN, _TF_MAP
    if _BRIDGE_READY:
        return True
    if not CHART_APP_DIR.exists() or not CHART_DB_PATH.exists():
        return False
    try:
        if str(CHART_APP_DIR) not in sys.path:
            sys.path.insert(0, str(CHART_APP_DIR))
        # Provide lightweight data_loader shim so strategy.py imports without requiring tvDatafeed
        if "data_loader" not in sys.modules:
            shim = types.ModuleType("data_loader")
            shim.NSEDataLoader = _SQLiteOHLCVLoader  # type: ignore[attr-defined]
            sys.modules["data_loader"] = shim
        from indicators import rsi
        from strategy import (
            TIMEFRAME_ORDER,
            TF_LABEL_TO_CODE,
            StructureInterpreter,
            analyze_timeframe_df,
            compute_buy_plan,
            score_cached_top_down,
        )

        _LOADER = _SQLiteOHLCVLoader(db_path=CHART_DB_PATH)
        _SCORE_FN = score_cached_top_down
        _ANALYZE_FN = analyze_timeframe_df
        _BUY_PLAN_FN = compute_buy_plan
        _INTERPRETER_CLS = StructureInterpreter
        _TF_ORDER = TIMEFRAME_ORDER
        _RSI_FN = rsi
        _TF_MAP = TF_LABEL_TO_CODE
        _BRIDGE_READY = True
        return True
    except Exception as exc:
        print(f"[technical_bridge init error]: {exc}")
        return False


def _latest_nse_trading_date() -> datetime:
    """
    Return the most recent NSE trading session date (09:00 EAT) as a naive EAT datetime.
    - Weekdays (Mon-Fri) at/after 09:00 EAT -> today 09:00
    - Weekdays before 09:00 EAT or Sat/Sun -> most recent prior weekday 09:00
    Never returns Saturday or Sunday, preventing duplicate weekend daily candles.
    """
    now_eat = datetime.now(EAT_TZ)
    d = now_eat.date()
    if now_eat.weekday() < 5 and now_eat.hour < 9:
        d = d - timedelta(days=1)
    while d.weekday() >= 5:
        d = d - timedelta(days=1)
    return datetime(d.year, d.month, d.day, 9, 0, 0)


def _estimate_strategy_target(
    spot: float,
    score: float,
    st_1d: Any,
    st_1w: Any,
) -> Dict[str, Any]:
    """
    Estimate structural Target Price and Invalidation directly from the Top-Down
    Nested-Fractal Market Structure Strategy (can be ABOVE or BELOW spot!).
    """
    # Prefer Daily swings for 3-week to 6-month target precision; fall back to Weekly
    primary = st_1d if (st_1d and st_1d.key_high and st_1d.key_low) else st_1w
    if primary is None or not primary.key_high or not primary.key_low or spot <= 0:
        return {}

    kh = float(primary.key_high.price)
    kl = float(primary.key_low.price)
    tf = primary.tf_code
    leg = max(abs(kh - kl), spot * 0.06)
    conviction = min(abs(score), 8.0) / 8.0
    ext_mult = 0.382 + 0.35 * conviction  # 0.382 (low conviction) -> 0.732 (max score 8.0)

    # Also incorporate Weekly range if available for broader structural targets
    w_high = float(st_1w.key_high.price) if (st_1w and st_1w.key_high) else kh
    w_low = float(st_1w.key_low.price) if (st_1w and st_1w.key_low) else kl

    if score >= 1.5 or (score > 0 and primary.structure == "BULLISH"):
        # Bullish Strategy -> Upside BOS High or Measured Move Fib Extension
        ref_high = max(kh, w_high) if (w_high > spot * 1.03 and w_high <= spot * 1.45) else kh
        if spot < ref_high * 0.96:
            target = ref_high
            basis = f"{tf} Bullish BOS High ({ref_high:.2f}) • Score {score:+.1f}"
        else:
            target = spot + min(leg * ext_mult, spot * 0.38)
            basis = f"{tf} Bullish Impulse Fib Extension • Score {score:+.1f}"
        invalidation = kl
        inv_label = f"{tf} HL Invalidation ({kl:.2f})"
    elif score <= -1.5 or (score < 0 and primary.structure == "BEARISH"):
        # Bearish Strategy -> Downside BOS Low or Bearish Measured Leg (BELOW SPOT!)
        ref_low = min(kl, w_low) if (w_low < spot * 0.97 and w_low >= spot * 0.55) else kl
        if spot > ref_low * 1.04:
            target = ref_low
            basis = f"{tf} Bearish BOS Low ({ref_low:.2f}) • Score {score:+.1f}"
        else:
            target = spot - min(leg * ext_mult, spot * 0.38)
            basis = f"{tf} Bearish Breakdown Extension • Score {score:+.1f}"
        invalidation = kh
        inv_label = f"{tf} LH Invalidation ({kh:.2f})"
    else:
        # Ranging / Neutral Strategy -> Structural Equilibrium Mean-Reversion (can be ABOVE or BELOW spot!)
        mid = (kh + kl) / 2.0
        if score >= 0.4:
            target = (mid + kh) / 2.0
        elif score <= -0.4:
            target = (mid + kl) / 2.0
        else:
            target = mid
        basis = f"{tf} Range Equilibrium ({kl:.2f}–{kh:.2f}) • Score {score:+.1f}"
        invalidation = kl if target >= spot else kh
        inv_label = f"{tf} Range {'Support' if target >= spot else 'Resistance'} ({invalidation:.2f})"

    # Guardrails: keep structural target within realistic 3-wk to 6-mo NSE envelope [-45%, +45%]
    target = round(max(spot * 0.55, min(spot * 1.45, target)), 2)
    pct_move = round(((target - spot) / spot) * 100.0, 1)

    return {
        "strategy_target_kes": target,
        "strategy_target_pct": pct_move,
        "strategy_direction": "UPSIDE" if target >= spot else "DOWNSIDE",
        "strategy_target_basis": basis,
        "invalidation_kes": round(invalidation, 2),
        "invalidation_label": inv_label,
        "key_high": round(kh, 2),
        "key_low": round(kl, 2),
    }


def get_technical_snapshot(
    ticker: str,
    fundamental_alpha: float = 0.0,
    live_price: Optional[float] = None,
    live_bar: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Return latest technical price, RSI(14), 5-TF structure states, strict >5.0 signal,
    strategy-derived Target Price (upside or downside), and confluence verdict for `ticker`.
    Automatically appends today's live NSEKE candle onto `df_1d` when live data is newer
    than the last cached candle in `nse_data.db`.
    """
    sym = ticker.strip().upper()
    if not _init_bridge():
        return {
            "available": False,
            "ticker": sym,
            "signal": "--",
            "score": 0.0,
            "cached_tfs": 0,
            "rsi_14": None,
            "tv_close": None,
            "tv_date": None,
            "tf_states": {},
            "confluence": "NO_TECH_CACHE",
        }

    try:
        df_1d = _LOADER.load_cached(sym, "1D")
        df_1w = _LOADER.load_cached(sym, "1W")

        # Merge today's live TradingView NSEKE bar onto df_1d BEFORE scoring so 5-TF score,
        # tf_states, target price, and trade plan are 100% consistent — and never append
        # duplicate weekend candles when markets are closed.
        live_candle_merged = False
        if df_1d is not None and not df_1d.empty and live_price and float(live_price) > 0:
            session_dt = _latest_nse_trading_date()
            last_bar_date = pd.Timestamp(df_1d["time"].iloc[-1]).date()
            lp = float(live_price)
            lo = float((live_bar or {}).get("open") or lp)
            lh = float((live_bar or {}).get("high") or max(lo, lp))
            ll = float((live_bar or {}).get("low") or min(lo, lp))
            lv = float((live_bar or {}).get("volume") or 0)

            if session_dt.date() > last_bar_date:
                session_ts = int(session_dt.replace(tzinfo=EAT_TZ).timestamp())
                new_row = pd.DataFrame(
                    [{
                        "timestamp": session_ts,
                        "open": lo,
                        "high": max(lh, lo, lp),
                        "low": min(ll, lo, lp),
                        "close": lp,
                        "volume": lv,
                        "time": pd.Timestamp(session_dt),
                    }]
                )
                df_1d = pd.concat([df_1d, new_row], ignore_index=True)
                live_candle_merged = True
            elif session_dt.date() == last_bar_date:
                # Same trading day: update last candle in-place if live price moved (no duplicate row)
                last_idx = df_1d.index[-1]
                prev_c = float(df_1d.at[last_idx, "close"])
                if abs(lp - prev_c) > 1e-6:
                    df_1d = df_1d.copy()
                    df_1d.at[last_idx, "close"] = lp
                    df_1d.at[last_idx, "high"] = max(float(df_1d.at[last_idx, "high"]), lh, lp)
                    df_1d.at[last_idx, "low"] = min(float(df_1d.at[last_idx, "low"]), ll, lp)
                    if lv > 0:
                        df_1d.at[last_idx, "volume"] = max(float(df_1d.at[last_idx, "volume"]), lv)
                    live_candle_merged = True

        tv_close: Optional[float] = None
        tv_date: Optional[str] = None
        tv_last_vol: float = 0.0
        rsi_val: Optional[float] = None
        chg_1d_pct: Optional[float] = None

        if df_1d is not None and not df_1d.empty:
            tv_close = round(float(df_1d["close"].iloc[-1]), 2)
            tv_date = str(df_1d["time"].iloc[-1])[:10]
            try:
                tv_last_vol = float(df_1d["volume"].iloc[-1] or 0.0)
            except Exception:
                tv_last_vol = 0.0
            if len(df_1d) >= 2:
                prev = float(df_1d["close"].iloc[-2])
                if prev > 0:
                    chg_1d_pct = round((tv_close - prev) / prev * 100.0, 2)
            r = _RSI_FN(df_1d["close"], 14)
            if not r.empty and r.iloc[-1] == r.iloc[-1]:
                rsi_val = round(float(r.iloc[-1]), 1)

        analyses: Dict[str, Any] = {}
        tf_states = {}
        cached_tfs = 0
        st_1d = None
        st_1w = None
        for label in _TF_ORDER:
            code = _TF_MAP[label]
            df_tf = df_1d if code == "1D" else (df_1w if code == "1W" else _LOADER.load_cached(sym, code))
            if df_tf is not None and not df_tf.empty:
                cached_tfs += 1
            st = _ANALYZE_FN(df_tf if df_tf is not None else pd.DataFrame(), code)
            analyses[label] = st
            if df_tf is not None and not df_tf.empty:
                if code == "1D":
                    st_1d = st
                elif code == "1W":
                    st_1w = st
                tf_states[code] = {
                    "structure": st.structure,
                    "internal_structure": st.internal_structure,
                    "pullback": st.pullback,
                    "state": st.state,
                    "bars": st.bar_count,
                    "key_high": round(float(st.key_high.price), 2) if st.key_high else None,
                    "key_low": round(float(st.key_low.price), 2) if st.key_low else None,
                    "aoi": st.aoi,
                }

        # Compute 5-TF score from the exact same `analyses` used for tf_states, target & trade_plan
        if cached_tfs > 0 and _INTERPRETER_CLS is not None:
            _, _, _, sc = _INTERPRETER_CLS(analyses).overall_bias()
            if sc > 5.0:
                sig = f"BUY {sc:+.1f}"
            elif sc < -5.0:
                sig = f"SELL {sc:+.1f}"
            else:
                sig = "--"
        else:
            sc, sig = 0.0, "--"

        spot_ref = float(live_price) if (live_price and live_price > 0) else (tv_close or 0.0)
        target_info = _estimate_strategy_target(spot_ref, float(sc), st_1d, st_1w) if spot_ref > 0 else {}
        exec_st = st_1d if st_1d is not None else st_1w
        trade_plan = (
            _BUY_PLAN_FN(exec_st, htf_analysis=st_1w, score=float(sc))
            if (_BUY_PLAN_FN is not None and exec_st is not None)
            else {}
        )

        # Combined Institutional Confluence Verdict
        if sc > 5.0 and fundamental_alpha >= 72:
            confluence = "STRONG CONFLUENCE BUY"
        elif sc > 5.0:
            confluence = "TECHNICAL BUY (>5.0)"
        elif sc < -5.0 and fundamental_alpha < 70:
            confluence = "CONFLUENCE SELL / AVOID"
        elif sc < -5.0:
            confluence = "VALUE TRAP / WAIT (TECH SELL)"
        elif fundamental_alpha >= 80:
            confluence = "FUNDAMENTAL WATCH (WAIT FOR TECH)"
        else:
            confluence = "NEUTRAL / MIXED"

        out: Dict[str, Any] = {
            "available": tv_close is not None,
            "ticker": sym,
            "signal": sig,
            "score": round(float(sc), 1),
            "cached_tfs": int(cached_tfs),
            "rsi_14": rsi_val,
            "tv_close": tv_close,
            "tv_chg_1d_pct": chg_1d_pct,
            "tv_date": tv_date,
            "tv_last_vol": tv_last_vol,
            "live_candle_merged": live_candle_merged,
            "tf_states": tf_states,
            "confluence": confluence,
            "trade_plan": trade_plan,
        }
        out.update(target_info)
        return out
    except Exception as exc:
        return {
            "available": False,
            "ticker": sym,
            "signal": "--",
            "score": 0.0,
            "cached_tfs": 0,
            "rsi_14": None,
            "tv_close": None,
            "tv_date": None,
            "tf_states": {},
            "confluence": f"ERROR: {exc}",
        }


def launch_chart_terminal(ticker: str) -> Dict[str, Any]:
    """Spawn the desktop NSE Pro Charting Terminal directly on `ticker` (no CMD window)."""
    sym = ticker.strip().upper()
    py_exe = CHART_PYTHONW if CHART_PYTHONW.exists() else CHART_PYTHON
    script = CHART_LAUNCHER_SCRIPT if CHART_LAUNCHER_SCRIPT.exists() else CHART_APP_SCRIPT
    if not py_exe.exists() or not script.exists():
        return {"status": "error", "message": f"Chart terminal not found at {CHART_APP_DIR}"}
    try:
        subprocess.Popen(
            [str(py_exe), str(script), "--ticker", sym],
            cwd=str(CHART_APP_DIR),
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000),
        )
        return {"status": "launched", "ticker": sym}
    except Exception as exc:
        return {"status": "error", "message": str(exc)}
