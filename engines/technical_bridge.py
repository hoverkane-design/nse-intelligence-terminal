#!/usr/bin/env python3
"""
Technical Bridge: Connects `nse-intelligence-terminal` directly to `nse-charting-app`
======================================================================================
1. Reads cached multi-timeframe OHLCV bars (`1W`, `1D`, `4H`, `2H`, `1H`) from
   `C:/users/alex/nse-charting-app/nse_data.db` (read-only).
2. Computes the Top-Down Nested-Fractal 5-Timeframe Market Structure score (`-8.0` to `+8.0`)
   and strict `|score| > 5.0` BUY/SELL signal alongside RSI(14) and latest TradingView spot price.
3. Combines Fundamental Alpha Score + Technical Score into an institutional Confluence Verdict.
4. Supports 1-click launch of the desktop `nse-charting-app` directly on any selected NSE ticker.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, Optional

CHART_APP_DIR = Path(r"C:\users\alex\nse-charting-app")
CHART_DB_PATH = CHART_APP_DIR / "nse_data.db"
CHART_PYTHON = CHART_APP_DIR / ".venv" / "Scripts" / "python.exe"
CHART_APP_SCRIPT = CHART_APP_DIR / "app.py"

_BRIDGE_READY = False
_LOADER = None
_SCORE_FN = None
_ANALYZE_FN = None
_RSI_FN = None
_TF_MAP = None


def _init_bridge() -> bool:
    global _BRIDGE_READY, _LOADER, _SCORE_FN, _ANALYZE_FN, _RSI_FN, _TF_MAP
    if _BRIDGE_READY:
        return True
    if not CHART_APP_DIR.exists() or not CHART_DB_PATH.exists():
        return False
    try:
        if str(CHART_APP_DIR) not in sys.path:
            sys.path.insert(0, str(CHART_APP_DIR))
        from data_loader import NSEDataLoader
        from indicators import rsi
        from strategy import TF_LABEL_TO_CODE, analyze_timeframe_df, score_cached_top_down

        _LOADER = NSEDataLoader(db_path=CHART_DB_PATH)
        _SCORE_FN = score_cached_top_down
        _ANALYZE_FN = analyze_timeframe_df
        _RSI_FN = rsi
        _TF_MAP = TF_LABEL_TO_CODE
        _BRIDGE_READY = True
        return True
    except Exception:
        return False


def get_technical_snapshot(ticker: str, fundamental_alpha: float = 0.0) -> Dict[str, Any]:
    """
    Return latest technical price, RSI(14), 5-TF structure states, strict >5.0 signal,
    and combined Fundamental + Technical confluence verdict for `ticker`.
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
        sc, sig, cached_tfs = _SCORE_FN(_LOADER, sym, threshold=5.0)
        df_1d = _LOADER.load_cached(sym, "1D")

        tv_close: Optional[float] = None
        tv_date: Optional[str] = None
        rsi_val: Optional[float] = None
        chg_1d_pct: Optional[float] = None

        if df_1d is not None and not df_1d.empty:
            tv_close = round(float(df_1d["close"].iloc[-1]), 2)
            tv_date = str(df_1d["time"].iloc[-1])[:10]
            if len(df_1d) >= 2:
                prev = float(df_1d["close"].iloc[-2])
                if prev > 0:
                    chg_1d_pct = round((tv_close - prev) / prev * 100.0, 2)
            r = _RSI_FN(df_1d["close"], 14)
            if not r.empty and r.iloc[-1] == r.iloc[-1]:
                rsi_val = round(float(r.iloc[-1]), 1)

        tf_states = {}
        for label, code in _TF_MAP.items():
            df_tf = _LOADER.load_cached(sym, code)
            if df_tf is not None and not df_tf.empty:
                st = _ANALYZE_FN(df_tf, code)
                tf_states[code] = {
                    "structure": st.structure,
                    "pullback": st.pullback,
                    "state": st.state,
                    "bars": st.bar_count,
                }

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

        return {
            "available": tv_close is not None,
            "ticker": sym,
            "signal": sig,
            "score": round(float(sc), 1),
            "cached_tfs": int(cached_tfs),
            "rsi_14": rsi_val,
            "tv_close": tv_close,
            "tv_chg_1d_pct": chg_1d_pct,
            "tv_date": tv_date,
            "tf_states": tf_states,
            "confluence": confluence,
        }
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
    """Spawn the desktop NSE Pro Charting Terminal directly on `ticker`."""
    sym = ticker.strip().upper()
    if not CHART_PYTHON.exists() or not CHART_APP_SCRIPT.exists():
        return {"status": "error", "message": f"Chart terminal not found at {CHART_APP_DIR}"}
    try:
        subprocess.Popen(
            [str(CHART_PYTHON), str(CHART_APP_SCRIPT), "--ticker", sym],
            cwd=str(CHART_APP_DIR),
            creationflags=getattr(subprocess, "DETACHED_PROCESS", 0),
        )
        return {"status": "launched", "ticker": sym}
    except Exception as exc:
        return {"status": "error", "message": str(exc)}
