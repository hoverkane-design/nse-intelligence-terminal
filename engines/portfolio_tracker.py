#!/usr/bin/env python3
"""
Personal NSE Portfolio & Fee-Aware Position Tracker (`portfolio_tracker.py`)
============================================================================
Tracks real NSE stock positions locally in `data/portfolio.json` (100% private & offline):
  - Models both Kenya broker fee structures:
      * `percentage`: ~2.1% all-in percentage fee (digital apps with no flat minimum)
      * `min_100`: KES 100 minimum brokerage commission (+ 16% VAT) + ~0.34% NSE/CMA/CDSC levies (~KES 116+ min)
  - Computes True Break-Even Price (covering BOTH buy & sell fees), Net Liquidation P&L,
    Expected Annual Dividend Income (gross & net of 5% Kenyan resident WHT), and live alerts
    combining Strategy Stop/Target + 5-TF Technicals + 10-Yr Seasonality.
"""

from __future__ import annotations

import json
import os
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
PORTFOLIO_PATH = os.path.join(DATA_DIR, "portfolio.json")

DEFAULT_SETTINGS = {
    "fee_mode": "percentage",   # "percentage" or "min_100"
    "fee_pct": 2.1,             # Standard all-in NSE percentage (~1.76% comm + 16% VAT + 0.34% levies)
    "min_commission_kes": 100.0,
    "dividend_wht_pct": 5.0,    # Kenya resident dividend withholding tax (5%)
}


def compute_nse_trade_fee(trade_value_kes: float, settings: Optional[Dict[str, Any]] = None) -> float:
    """Compute realistic Kenya NSE transaction fee (brokerage + VAT + statutory levies) in KES."""
    val = max(0.0, float(trade_value_kes or 0.0))
    if val <= 0:
        return 0.0
    cfg = dict(DEFAULT_SETTINGS)
    if settings:
        cfg.update(settings)

    mode = str(cfg.get("fee_mode") or "percentage").lower()
    fee_pct = max(0.0, float(cfg.get("fee_pct") or 2.1)) / 100.0

    if mode == "min_100":
        # Traditional broker: max(1.76% of trade, KES 100 min) + 16% VAT on commission + 0.34% statutory levies
        min_comm = max(0.0, float(cfg.get("min_commission_kes") or 100.0))
        comm = max(val * 0.0176, min_comm)
        vat = comm * 0.16
        levies = val * 0.0034
        return round(comm + vat + levies, 2)

    # Pure percentage digital platform (no flat minimum)
    return round(val * fee_pct, 2)


def compute_breakeven_price(
    shares: int,
    total_buy_cost_kes: float,
    settings: Optional[Dict[str, Any]] = None,
) -> float:
    """Solve for the exact share price where net sale proceeds (after sell fee) equal total_buy_cost_kes."""
    qty = max(1, int(shares or 1))
    cost = max(0.0, float(total_buy_cost_kes or 0.0))
    if cost <= 0:
        return 0.0
    cfg = dict(DEFAULT_SETTINGS)
    if settings:
        cfg.update(settings)
    mode = str(cfg.get("fee_mode") or "percentage").lower()
    fee_pct = max(0.0, float(cfg.get("fee_pct") or 2.1)) / 100.0

    if mode == "min_100":
        min_comm = max(0.0, float(cfg.get("min_commission_kes") or 100.0))
        # Candidate 1: sell hits flat minimum commission (comm=min_comm, vat=0.16*min_comm, levies=0.0034*V)
        v_min_case = (cost + min_comm * 1.16) / (1.0 - 0.0034)
        # Candidate 2: sell is above percentage threshold (total sell rate ~2.3816%)
        pct_rate = 0.0176 * 1.16 + 0.0034
        v_pct_case = cost / (1.0 - pct_rate)
        req_val = max(v_min_case, v_pct_case)
        return round(req_val / qty, 2)

    req_val = cost / max(0.01, (1.0 - fee_pct))
    return round(req_val / qty, 2)


def load_portfolio_raw() -> Dict[str, Any]:
    if os.path.exists(PORTFOLIO_PATH):
        try:
            with open(PORTFOLIO_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    merged_settings = dict(DEFAULT_SETTINGS)
                    merged_settings.update(data.get("settings") or {})
                    return {
                        "settings": merged_settings,
                        "positions": list(data.get("positions") or []),
                        "closed_trades": list(data.get("closed_trades") or []),
                    }
        except Exception:
            pass
    return {
        "settings": dict(DEFAULT_SETTINGS),
        "positions": [],
        "closed_trades": [],
    }


def save_portfolio_raw(data: Dict[str, Any]) -> None:
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(PORTFOLIO_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def update_portfolio_settings(patch: Dict[str, Any]) -> Dict[str, Any]:
    raw = load_portfolio_raw()
    s = dict(raw["settings"])
    if "fee_mode" in patch and str(patch["fee_mode"]) in ("percentage", "min_100"):
        s["fee_mode"] = str(patch["fee_mode"])
    if "fee_pct" in patch and patch["fee_pct"] is not None:
        s["fee_pct"] = max(0.0, min(15.0, float(patch["fee_pct"])))
    if "min_commission_kes" in patch and patch["min_commission_kes"] is not None:
        s["min_commission_kes"] = max(0.0, min(2000.0, float(patch["min_commission_kes"])))
    if "dividend_wht_pct" in patch and patch["dividend_wht_pct"] is not None:
        s["dividend_wht_pct"] = max(0.0, min(30.0, float(patch["dividend_wht_pct"])))
    raw["settings"] = s
    save_portfolio_raw(raw)
    return s


def add_position(
    ticker: str,
    shares: int,
    buy_price: float,
    buy_date: Optional[str] = None,
    buy_fees_kes: Optional[float] = None,
    stop_loss: Optional[float] = None,
    target_price: Optional[float] = None,
    notes: str = "",
) -> Dict[str, Any]:
    raw = load_portfolio_raw()
    sym = str(ticker or "").strip().upper()
    qty = int(shares)
    px = round(float(buy_price), 2)
    if not sym or qty <= 0 or px <= 0:
        raise ValueError("Ticker, shares (>0), and buy price (>0) are required.")

    principal = qty * px
    fee = (
        round(float(buy_fees_kes), 2)
        if (buy_fees_kes is not None and str(buy_fees_kes).strip() != "")
        else compute_nse_trade_fee(principal, raw["settings"])
    )
    pos = {
        "id": uuid.uuid4().hex[:10],
        "ticker": sym,
        "shares": qty,
        "buy_price": px,
        "buy_date": (buy_date or datetime.now().strftime("%Y-%m-%d")).strip()[:10],
        "buy_fees_kes": fee,
        "stop_loss": round(float(stop_loss), 2) if (stop_loss is not None and str(stop_loss).strip() != "") else None,
        "target_price": round(float(target_price), 2) if (target_price is not None and str(target_price).strip() != "") else None,
        "notes": str(notes or "").strip()[:160],
    }
    raw["positions"].append(pos)
    save_portfolio_raw(raw)
    return pos


def close_position(
    pos_id: str,
    sell_price: float,
    sell_date: Optional[str] = None,
    sell_fees_kes: Optional[float] = None,
) -> Optional[Dict[str, Any]]:
    raw = load_portfolio_raw()
    target = None
    remaining = []
    for p in raw["positions"]:
        if p.get("id") == pos_id and target is None:
            target = p
        else:
            remaining.append(p)
    if target is None:
        return None

    qty = int(target["shares"])
    buy_px = float(target["buy_price"])
    sell_px = round(float(sell_price), 2)
    buy_cost = qty * buy_px + float(target.get("buy_fees_kes") or 0.0)
    gross_proceeds = qty * sell_px
    sell_fee = (
        round(float(sell_fees_kes), 2)
        if (sell_fees_kes is not None and str(sell_fees_kes).strip() != "")
        else compute_nse_trade_fee(gross_proceeds, raw["settings"])
    )
    net_proceeds = gross_proceeds - sell_fee
    net_pnl = round(net_proceeds - buy_cost, 2)
    net_pnl_pct = round((net_pnl / buy_cost) * 100.0, 2) if buy_cost > 0 else 0.0

    closed = {
        "id": target["id"],
        "ticker": target["ticker"],
        "shares": qty,
        "buy_date": target.get("buy_date", ""),
        "sell_date": (sell_date or datetime.now().strftime("%Y-%m-%d")).strip()[:10],
        "buy_price": buy_px,
        "sell_price": sell_px,
        "total_fees_kes": round(float(target.get("buy_fees_kes") or 0.0) + sell_fee, 2),
        "net_pnl_kes": net_pnl,
        "net_pnl_pct": net_pnl_pct,
        "notes": target.get("notes", ""),
    }
    raw["positions"] = remaining
    raw["closed_trades"].insert(0, closed)
    raw["closed_trades"] = raw["closed_trades"][:100]
    save_portfolio_raw(raw)
    return closed


def delete_position(pos_id: str) -> bool:
    raw = load_portfolio_raw()
    before = len(raw["positions"])
    raw["positions"] = [p for p in raw["positions"] if p.get("id") != pos_id]
    changed = len(raw["positions"]) != before
    if not changed:
        before_c = len(raw["closed_trades"])
        raw["closed_trades"] = [c for c in raw["closed_trades"] if c.get("id") != pos_id]
        changed = len(raw["closed_trades"]) != before_c
    if changed:
        save_portfolio_raw(raw)
    return changed


def build_portfolio_snapshot(companies: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """Enrich saved positions with live NSE prices, fees, break-even, dividends & strategy alerts."""
    raw = load_portfolio_raw()
    settings = raw["settings"]
    wht_mult = 1.0 - (float(settings.get("dividend_wht_pct", 5.0)) / 100.0)

    enriched_positions: List[Dict[str, Any]] = []
    sector_totals: Dict[str, float] = {}

    tot_principal = 0.0
    tot_buy_fees = 0.0
    tot_invested = 0.0
    tot_mkt_val = 0.0
    tot_est_sell_fees = 0.0
    tot_net_liq = 0.0
    tot_div_gross = 0.0
    tot_div_net = 0.0
    alert_count = 0

    for p in raw["positions"]:
        sym = str(p.get("ticker", "")).upper()
        qty = int(p.get("shares") or 0)
        buy_px = float(p.get("buy_price") or 0.0)
        buy_fee = float(p.get("buy_fees_kes") or 0.0)
        principal = round(qty * buy_px, 2)
        total_cost = round(principal + buy_fee, 2)

        comp = companies.get(sym) or {}
        live_px = float(comp.get("price_kes") or buy_px)
        sector = comp.get("sector") or "Other"
        name = comp.get("name") or sym
        tech = comp.get("technical") or {}
        seas = comp.get("seasonality") or {}
        a7 = comp.get("audited_7yr") or {}
        dps_last = float((a7.get("dps_kes") or [0.0])[-1]) + float((a7.get("special_dps_kes") or [0.0])[-1])

        mkt_val = round(qty * live_px, 2)
        est_sell_fee = compute_nse_trade_fee(mkt_val, settings)
        net_liq = round(mkt_val - est_sell_fee, 2)
        gross_pnl = round(mkt_val - principal, 2)
        gross_pnl_pct = round((gross_pnl / principal) * 100.0, 2) if principal > 0 else 0.0
        net_pnl = round(net_liq - total_cost, 2)
        net_pnl_pct = round((net_pnl / total_cost) * 100.0, 2) if total_cost > 0 else 0.0
        breakeven = compute_breakeven_price(qty, total_cost, settings)
        be_gap_pct = round(((breakeven - live_px) / live_px) * 100.0, 2) if live_px > 0 else 0.0

        annual_div_gross = round(qty * dps_last, 2)
        annual_div_net = round(annual_div_gross * wht_mult, 2)

        # Effective stop-loss and target (user override or strategy structural fallback)
        tp_plan = tech.get("trade_plan") or {}
        eff_stop = p.get("stop_loss") if p.get("stop_loss") is not None else tp_plan.get("stop_loss")
        eff_target = p.get("target_price") if p.get("target_price") is not None else comp.get("fair_value_kes")

        # Live position alert badge
        status = "ON_TRACK"
        status_label = "HOLDING / ON TRACK"
        status_color = "green"
        if eff_stop is not None and live_px <= float(eff_stop):
            status = "STOP_HIT"
            status_label = f"STOP HIT (<= {float(eff_stop):.2f})"
            status_color = "red"
            alert_count += 1
        elif eff_target is not None and live_px >= float(eff_target) and float(eff_target) > buy_px:
            status = "TARGET_HIT"
            status_label = f"TARGET HIT (>= {float(eff_target):.2f})"
            status_color = "cyan"
            alert_count += 1
        elif float(tech.get("score") or 0.0) <= -5.0:
            status = "TECH_SELL"
            status_label = f"5-TF TECH SELL ({tech.get('signal')})"
            status_color = "red"
            alert_count += 1
        elif seas.get("signal") == "SEASONAL_DANGER":
            status = "SEASONAL_DANGER"
            status_label = f"SEASONAL DANGER ({seas.get('ref_month_label')})"
            status_color = "amber"
            alert_count += 1

        tot_principal += principal
        tot_buy_fees += buy_fee
        tot_invested += total_cost
        tot_mkt_val += mkt_val
        tot_est_sell_fees += est_sell_fee
        tot_net_liq += net_liq
        tot_div_gross += annual_div_gross
        tot_div_net += annual_div_net
        sector_totals[sector] = round(sector_totals.get(sector, 0.0) + mkt_val, 2)

        enriched_positions.append(
            {
                "id": p["id"],
                "ticker": sym,
                "name": name,
                "sector": sector,
                "shares": qty,
                "buy_date": p.get("buy_date", ""),
                "buy_price": round(buy_px, 2),
                "live_price": round(live_px, 2),
                "principal_kes": principal,
                "buy_fees_kes": round(buy_fee, 2),
                "total_cost_kes": total_cost,
                "market_value_kes": mkt_val,
                "est_sell_fee_kes": est_sell_fee,
                "net_liquidation_kes": net_liq,
                "gross_pnl_kes": gross_pnl,
                "gross_pnl_pct": gross_pnl_pct,
                "net_pnl_kes": net_pnl,
                "net_pnl_pct": net_pnl_pct,
                "breakeven_price": breakeven,
                "breakeven_gap_pct": be_gap_pct,
                "dps_kes": round(dps_last, 2),
                "annual_div_gross_kes": annual_div_gross,
                "annual_div_net_kes": annual_div_net,
                "stop_loss": round(float(eff_stop), 2) if eff_stop is not None else None,
                "target_price": round(float(eff_target), 2) if eff_target is not None else None,
                "tech_signal": tech.get("signal", "--"),
                "tech_score": tech.get("score", 0.0),
                "status": status,
                "status_label": status_label,
                "status_color": status_color,
                "notes": p.get("notes", ""),
            }
        )

    tot_net_pnl = round(tot_net_liq - tot_invested, 2)
    tot_net_pnl_pct = round((tot_net_pnl / tot_invested) * 100.0, 2) if tot_invested > 0 else 0.0
    tot_realized = round(sum(float(c.get("net_pnl_kes") or 0.0) for c in raw["closed_trades"]), 2)
    port_div_yield = round((tot_div_net / tot_mkt_val) * 100.0, 2) if tot_mkt_val > 0 else 0.0

    sector_allocation = [
        {
            "sector": sec,
            "value_kes": val,
            "weight_pct": round((val / tot_mkt_val) * 100.0, 1) if tot_mkt_val > 0 else 0.0,
        }
        for sec, val in sorted(sector_totals.items(), key=lambda kv: kv[1], reverse=True)
    ]

    return {
        "settings": settings,
        "summary": {
            "positions_count": len(enriched_positions),
            "total_principal_kes": round(tot_principal, 2),
            "total_buy_fees_kes": round(tot_buy_fees, 2),
            "total_invested_kes": round(tot_invested, 2),
            "total_market_value_kes": round(tot_mkt_val, 2),
            "total_est_sell_fees_kes": round(tot_est_sell_fees, 2),
            "total_net_liquidation_kes": round(tot_net_liq, 2),
            "total_net_pnl_kes": tot_net_pnl,
            "total_net_pnl_pct": tot_net_pnl_pct,
            "total_realized_pnl_kes": tot_realized,
            "annual_div_gross_kes": round(tot_div_gross, 2),
            "annual_div_net_kes": round(tot_div_net, 2),
            "portfolio_net_yield_pct": port_div_yield,
            "alert_count": alert_count,
        },
        "positions": enriched_positions,
        "closed_trades": raw["closed_trades"],
        "sector_allocation": sector_allocation,
    }
