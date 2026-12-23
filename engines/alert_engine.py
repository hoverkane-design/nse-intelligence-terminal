#!/usr/bin/env python3
"""
Zero-Exposure Outbound NSE Watchlist & Alert Engine (`alert_engine.py`)
=======================================================================
100% outbound-only architecture (zero inbound ports exposed on the PC):
  - Evaluates all 41 NSE companies & user watchlist for:
      1. Strategy Signal Triggers (Top-Down 5-TF Score >= +5.0 BUY or <= -5.0 SELL)
      2. Custom Price Target Alerts (Spot >= Alert Above or Spot <= Alert Below)
      3. Key Structural Pullback / Breakout Proximity (within 2.5% of 1D HL Support or BOS High)
      4. Breaking Direct-Article Company News (Business Daily / Capital FM / KWS)
  - Delivers instant alerts to your phone via:
      * Email (SMTP STARTTLS — e.g., Gmail App Password -> instant phone push via Gmail app)
      * Optional ntfy.sh private topic (outbound HTTPS POST -> instant mobile push)
  - Stores config & alert cooldown history locally in gitignored `data/alerts_config.json`
    and `data/alerts_history.json` so credentials never leave this machine.
"""

from __future__ import annotations

import json
import os
import smtplib
import ssl
import time
import urllib.request
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
CONFIG_PATH = DATA_DIR / "alerts_config.json"
HISTORY_PATH = DATA_DIR / "alerts_history.json"

DEFAULT_CONFIG: Dict[str, Any] = {
    "enabled": False,
    "scan_entire_market_signals": True,
    "alert_on_news": True,
    "alert_on_support_zone": True,
    "min_buy_upside_pct": 8.0,        # Must clear ~4.2% NSE round-trip fees with real profit room
    "min_buy_turnover_kes": 250000.0, # Block 1-share / odd-lot NSE breakout spikes
    "cooldown_hours": 6,
    "interval_minutes": 10,
    "email_enabled": True,
    "smtp_host": "smtp.gmail.com",
    "smtp_port": 587,
    "smtp_user": "",
    "smtp_pass": "",
    "recipient_email": "",
    "ntfy_enabled": False,
    "ntfy_topic": "",
    "watchlist": {
        "COOP": {"above": None, "below": None, "note": "5-TF BUY watchlist"},
        "EQTY": {"above": None, "below": None, "note": "Core banking anchor"},
        "KCB": {"above": None, "below": None, "note": "Post-NBK dividend play"},
        "SCOM": {"above": None, "below": None, "note": "Safaricom core"},
        "CTUM": {"above": None, "below": None, "note": "NAV discount & Kimani buying"},
        "UNGA": {"above": None, "below": None, "note": "FY26 turnaround"},
        "BOC": {"above": None, "below": None, "note": "Net-cash high yield"},
    },
}


def load_alerts_config() -> Dict[str, Any]:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    cfg = json.loads(json.dumps(DEFAULT_CONFIG))
    if CONFIG_PATH.exists():
        try:
            saved = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                cfg.update({k: v for k, v in saved.items() if k != "watchlist"})
                if isinstance(saved.get("watchlist"), dict):
                    cfg["watchlist"] = saved["watchlist"]
        except Exception:
            pass
    # Allow optional environment variable override for secrets
    if os.environ.get("NSE_SMTP_USER") and not cfg.get("smtp_user"):
        cfg["smtp_user"] = os.environ["NSE_SMTP_USER"]
    if os.environ.get("NSE_SMTP_PASS") and not cfg.get("smtp_pass"):
        cfg["smtp_pass"] = os.environ["NSE_SMTP_PASS"]
    if os.environ.get("NSE_ALERT_EMAIL") and not cfg.get("recipient_email"):
        cfg["recipient_email"] = os.environ["NSE_ALERT_EMAIL"]
    return cfg


def save_alerts_config(updates: Dict[str, Any]) -> Dict[str, Any]:
    cfg = load_alerts_config()
    for k, v in updates.items():
        if k == "smtp_pass" and (v is None or str(v).strip() == "" or str(v).strip() == "********"):
            # Keep existing password when masked placeholder is submitted
            continue
        if k in DEFAULT_CONFIG:
            cfg[k] = v
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    return cfg


def public_alerts_config(cfg: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Return config safe for browser display (never sends raw SMTP password back to client)."""
    c = dict(cfg or load_alerts_config())
    has_pw = bool(str(c.get("smtp_pass") or "").strip())
    c["smtp_pass_configured"] = has_pw
    c["smtp_pass"] = "********" if has_pw else ""
    return c


def load_alert_history() -> List[Dict[str, Any]]:
    if not HISTORY_PATH.exists():
        return []
    try:
        data = json.loads(HISTORY_PATH.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _save_alert_history(items: List[Dict[str, Any]]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    HISTORY_PATH.write_text(json.dumps(items[:150], indent=2), encoding="utf-8")


def evaluate_live_alerts(
    companies: Dict[str, Dict[str, Any]],
    market_news: Optional[List[Dict[str, str]]] = None,
    cfg: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, Any]]:
    """Evaluate all active alert conditions across watchlist & 5-TF strategy signals."""
    cfg = cfg or load_alerts_config()
    watchlist: Dict[str, Dict[str, Any]] = cfg.get("watchlist") or {}
    scan_all = bool(cfg.get("scan_entire_market_signals", True))
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S EAT")

    alerts: List[Dict[str, Any]] = []

    for sym, comp in sorted(companies.items()):
        in_watch = sym in watchlist
        watch_rule = watchlist.get(sym) or {}
        spot = float(comp.get("price_kes") or 0.0)
        target = float(comp.get("fair_value_kes") or spot)
        tgt_pct = float(comp.get("forensic_metrics", {}).get("upside_to_fair_value_pct", 0.0))
        alpha = int(comp.get("forensic_metrics", {}).get("alpha_score", 0))
        tech = comp.get("technical") or {}
        sc = float(tech.get("score") or 0.0)
        sig = str(tech.get("signal") or "--")
        kh = tech.get("key_high")
        kl = tech.get("key_low")

        # 1. Strict Strategy BUY (> +5.0) or SELL (< -5.0) Signal
        if in_watch or scan_all:
            if sc > 5.0:
                tf_states = tech.get("tf_states") or {}
                min_upside = float(cfg.get("min_buy_upside_pct") or 8.0)
                min_turnover = float(cfg.get("min_buy_turnover_kes") or 250000.0)

                # Filter A: Strict 4-TF alignment (1W + 1D + 4H + 2H ALL BULLISH, no 4H/2H internal bear break)
                all4_bull = all(
                    (tf_states.get(code) or {}).get("structure") == "BULLISH"
                    for code in ("1W", "1D", "4H", "2H")
                )
                int_bear_break = any(
                    (tf_states.get(code) or {}).get("internal_structure") == "BEARISH"
                    for code in ("4H", "2H")
                )

                # Filter B: Fee-clearing upside (>= +8% gross vs ~4.2% NSE round-trip fees)
                clears_fees = tgt_pct >= min_upside

                # Filter C: AOI discipline (not fallen below 2H/1D AOI support, not chasing >4.5% above 2H AOI)
                aoi_2h = (tf_states.get("2H") or {}).get("aoi") or {}
                aoi_1d = (tf_states.get("1D") or {}).get("aoi") or {}
                aoi_ok = True
                if spot > 0:
                    if aoi_2h.get("zone_low") and spot < float(aoi_2h["zone_low"]) * 0.995:
                        aoi_ok = False
                    elif aoi_1d.get("zone_low") and spot < float(aoi_1d["zone_low"]) * 0.995:
                        aoi_ok = False
                    elif aoi_2h.get("zone_high") and spot > float(aoi_2h["zone_high"]) * 1.045:
                        aoi_ok = False

                # Filter D: Anti-odd-lot liquidity check (blocks 1-share / 121-share NSE spike alerts)
                day_vol = max(float(comp.get("live_volume") or 0.0), float(tech.get("tv_last_vol") or 0.0))
                turnover_kes = day_vol * spot if (day_vol > 0 and spot > 0) else 0.0
                liquid_ok = (day_vol == 0.0) or (turnover_kes >= min_turnover)

                if all4_bull and not int_bear_break and clears_fees and aoi_ok and liquid_ok:
                    alerts.append({
                        "key": f"STRAT_BUY:{sym}:{sig}",
                        "severity": "BULLISH",
                        "type": "STRATEGY_BUY_SIGNAL",
                        "ticker": sym,
                        "title": f"{sym} ({comp['name']}): {sig} — Spot KES {spot:.2f} → Target KES {target:.2f} ({tgt_pct:+.1f}%)",
                        "detail": (
                            f"5-TF Score {sc:+.1f}/8.0 | Alpha {alpha}/99 | "
                            f"4-TF Aligned + AOI Valid | Turnover KES {turnover_kes:,.0f} | "
                            f"{comp.get('target_basis', '')} | {comp.get('invalidation_label', '')}"
                        ),
                        "url": "",
                        "triggered_at": now_str,
                        "watched": in_watch,
                    })
            elif sc < -5.0:
                alerts.append({
                    "key": f"STRAT_SELL:{sym}:{sig}",
                    "severity": "BEARISH",
                    "type": "STRATEGY_SELL_WARNING",
                    "ticker": sym,
                    "title": f"{sym} ({comp['name']}): {sig} — Downside Risk to KES {target:.2f} ({tgt_pct:+.1f}%)",
                    "detail": f"5-TF Score {sc:+.1f}/8.0 | Alpha {alpha}/99 | {comp.get('target_basis', '')} | {comp.get('invalidation_label', '')}",
                    "url": "",
                    "triggered_at": now_str,
                    "watched": in_watch,
                })

        # 2. Custom Watchlist Price Target Triggers
        if in_watch and spot > 0:
            above = watch_rule.get("above")
            below = watch_rule.get("below")
            if above is not None and str(above).strip() != "":
                ab_v = float(above)
                if spot >= ab_v:
                    alerts.append({
                        "key": f"PRICE_ABOVE:{sym}:{ab_v}",
                        "severity": "BULLISH",
                        "type": "PRICE_TARGET_ABOVE",
                        "ticker": sym,
                        "title": f"{sym} crossed ABOVE your alert KES {ab_v:.2f} (Live: KES {spot:.2f})",
                        "detail": f"Note: {watch_rule.get('note') or 'Custom upside trigger'} | Strategy Score {sc:+.1f}",
                        "url": "",
                        "triggered_at": now_str,
                        "watched": True,
                    })
            if below is not None and str(below).strip() != "":
                bl_v = float(below)
                if spot <= bl_v:
                    alerts.append({
                        "key": f"PRICE_BELOW:{sym}:{bl_v}",
                        "severity": "WARNING",
                        "type": "PRICE_TARGET_BELOW",
                        "ticker": sym,
                        "title": f"{sym} dipped BELOW your alert KES {bl_v:.2f} (Live: KES {spot:.2f})",
                        "detail": f"Note: {watch_rule.get('note') or 'Custom pullback / stop trigger'} | Strategy Score {sc:+.1f}",
                        "url": "",
                        "triggered_at": now_str,
                        "watched": True,
                    })

            # 3. Structural Support / BOS Breakout Proximity on Watched Tickers
            if cfg.get("alert_on_support_zone", True):
                if kl and sc > 0 and 0 <= ((spot - float(kl)) / spot) <= 0.03:
                    alerts.append({
                        "key": f"SUPP_ZONE:{sym}:{kl}",
                        "severity": "BULLISH",
                        "type": "PULLBACK_SUPPORT_ZONE",
                        "ticker": sym,
                        "title": f"{sym} near 1D HL Support KES {float(kl):.2f} (Live: KES {spot:.2f})",
                        "detail": f"Bullish pullback zone within 3% of HL invalidation | Target KES {target:.2f} ({tgt_pct:+.1f}%)",
                        "url": "",
                        "triggered_at": now_str,
                        "watched": True,
                    })
                elif kh and sc > 0 and 0 <= ((float(kh) - spot) / spot) <= 0.025:
                    alerts.append({
                        "key": f"BOS_BREAK:{sym}:{kh}",
                        "severity": "BULLISH",
                        "type": "BOS_BREAKOUT_WATCH",
                        "ticker": sym,
                        "title": f"{sym} approaching 1D BOS High Breakout KES {float(kh):.2f} (Live: KES {spot:.2f})",
                        "detail": f"Within 2.5% of upside Break of Structure | 5-TF Score {sc:+.1f}",
                        "url": "",
                        "triggered_at": now_str,
                        "watched": True,
                    })

    # 4. Breaking Direct-Article News Mentioning Watched Tickers
    if cfg.get("alert_on_news", True) and market_news and watchlist:
        watched_set = set(watchlist.keys())
        for item in market_news:
            tag_list = [x.strip().upper() for x in str(item.get("tickers") or "").split(",") if x.strip()]
            hit_syms = [s for s in tag_list if s in watched_set]
            if hit_syms and item.get("url"):
                primary_sym = hit_syms[0]
                alerts.append({
                    "key": f"NEWS:{primary_sym}:{item['url']}",
                    "severity": "INFO",
                    "type": "BREAKING_NEWS_HIT",
                    "ticker": primary_sym,
                    "title": f"[{', '.join(hit_syms)}] {item.get('title', '')}",
                    "detail": f"{item.get('source', '')} ({item.get('published', '')}) — {item.get('taylor_knock_on', '')}",
                    "url": item.get("url", ""),
                    "triggered_at": now_str,
                    "watched": True,
                })

    # Sort: watched alerts first, then bullish buys, then sells, then news
    priority = {
        "PRICE_TARGET_ABOVE": 0,
        "PRICE_TARGET_BELOW": 0,
        "STRATEGY_BUY_SIGNAL": 1,
        "PULLBACK_SUPPORT_ZONE": 2,
        "BOS_BREAKOUT_WATCH": 2,
        "STRATEGY_SELL_WARNING": 3,
        "BREAKING_NEWS_HIT": 4,
    }
    alerts.sort(key=lambda a: (0 if a.get("watched") else 1, priority.get(a["type"], 9), a["ticker"]))
    return alerts


def _ascii_header(text: str, max_len: int = 120) -> str:
    """Convert Unicode punctuation to safe ASCII so HTTP headers never fail latin-1 encoding."""
    cleaned = (
        str(text or "")
        .replace("\u2014", "-")
        .replace("\u2013", "-")
        .replace("\u2192", "->")
        .replace("\u2022", "|")
        .replace("\u2713", "OK")
    )
    cleaned = cleaned.encode("ascii", errors="ignore").decode("ascii")
    return " ".join(cleaned.split())[:max_len]


def send_email_alert(subject: str, html_body: str, text_body: str, cfg: Optional[Dict[str, Any]] = None) -> Tuple[bool, str]:
    """Send outbound TLS/SSL email via SMTP (auto-falls back from STARTTLS 587 to SMTP_SSL 465)."""
    cfg = cfg or load_alerts_config()
    host = str(cfg.get("smtp_host") or "smtp.gmail.com").strip()
    port = int(cfg.get("smtp_port") or 587)
    user = str(cfg.get("smtp_user") or "").strip()
    pw = str(cfg.get("smtp_pass") or "").strip()
    if "gmail.com" in host.lower():
        # Google displays 16-char App Passwords with spaces ("xxxx xxxx xxxx xxxx"); strip them safely
        pw = pw.replace(" ", "")
    to_addr = str(cfg.get("recipient_email") or user).strip()

    if not user or not pw or not to_addr:
        return False, "SMTP email/app-password or recipient address not configured yet."

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = user
    msg["To"] = to_addr
    msg.attach(MIMEText(text_body, "plain", "utf-8"))
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    context = ssl.create_default_context()
    attempts = [(port, port == 465)]
    if port == 587:
        attempts.append((465, True))
    elif port == 465:
        attempts.append((587, False))

    last_err = ""
    for try_port, use_ssl in attempts:
        try:
            if use_ssl:
                with smtplib.SMTP_SSL(host, try_port, timeout=15, context=context) as server:
                    server.ehlo()
                    server.login(user, pw)
                    server.sendmail(user, [to_addr], msg.as_string())
            else:
                with smtplib.SMTP(host, try_port, timeout=15) as server:
                    server.ehlo()
                    server.starttls(context=context)
                    server.ehlo()
                    server.login(user, pw)
                    server.sendmail(user, [to_addr], msg.as_string())
            return True, f"Email sent to {to_addr} (port {try_port})"
        except (smtplib.SMTPAuthenticationError, smtplib.SMTPServerDisconnected) as exc:
            if "gmail.com" in host.lower():
                if len(pw) != 16:
                    return (
                        False,
                        f"Gmail rejected login (535 BadCredentials): your saved password is {len(pw)} characters, "
                        f"not a 16-character Google App Password. Turn on 2-Step Verification and create one at "
                        f"https://myaccount.google.com/apppasswords (do NOT use your normal Gmail password).",
                    )
                return (
                    False,
                    "Gmail rejected login (535 BadCredentials) — verify your Gmail address and 16-character App Password at https://myaccount.google.com/apppasswords.",
                )
            return False, f"SMTP Auth failed: {exc}"
        except Exception as exc:
            last_err = f"port {try_port}: {exc}"

    return False, f"SMTP error ({last_err})"


def send_ntfy_push(title: str, message: str, click_url: str = "", cfg: Optional[Dict[str, Any]] = None) -> Tuple[bool, str]:
    """Optional outbound-only mobile push via ntfy.sh (zero open ports on PC)."""
    cfg = cfg or load_alerts_config()
    raw_topic = str(cfg.get("ntfy_topic") or "").strip()
    # Allow user to paste either "my-topic" or "https://ntfy.sh/my-topic"
    if raw_topic.startswith("http://") or raw_topic.startswith("https://"):
        topic = raw_topic.rstrip("/").rsplit("/", 1)[-1]
    else:
        topic = raw_topic.strip("/")
    if not cfg.get("ntfy_enabled") or not topic:
        return False, "ntfy disabled"
    url = f"https://ntfy.sh/{topic}"
    headers = {
        "Title": _ascii_header(title, 120) or "NSE Terminal Alert",
        "Priority": "high",
        "Tags": "chart_with_upwards_trend",
        "User-Agent": "NSE-Intelligence-Terminal/2.0",
    }
    if click_url and click_url.startswith(("http://", "https://")):
        headers["Click"] = _ascii_header(click_url, 500)
    try:
        ctx = ssl.create_default_context()
        req = urllib.request.Request(url, data=message.encode("utf-8"), headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=12, context=ctx) as resp:
            return True, f"ntfy push sent to '{topic}' ({resp.status})"
    except Exception as exc:
        return False, f"ntfy error: {exc}"


def format_alerts_digest(alerts: List[Dict[str, Any]]) -> Tuple[str, str, str]:
    now_str = datetime.now().strftime("%d %b %Y %H:%M EAT")
    buys = [a for a in alerts if a["severity"] == "BULLISH"]
    sells = [a for a in alerts if a["severity"] in ("BEARISH", "WARNING")]
    subject = f"[NSE Terminal] {len(alerts)} Live Alert(s) — {len(buys)} Bullish / {len(sells)} Risk ({now_str})"

    text_lines = [f"NSE Intelligence Terminal — Live Outbound Alerts ({now_str})", "=" * 68, ""]
    html_rows = []
    for a in alerts:
        color = "#10b981" if a["severity"] == "BULLISH" else ("#ef4444" if a["severity"] == "BEARISH" else ("#f59e0b" if a["severity"] == "WARNING" else "#06b6d4"))
        link_txt = f"\n   Read article: {a['url']}" if a.get("url") else ""
        text_lines.append(f"[{a['type']}] {a['title']}\n   {a['detail']}{link_txt}\n")
        link_html = f'<br><a href="{a["url"]}" style="color:#06b6d4;">Open Article ↗</a>' if a.get("url") else ""
        html_rows.append(
            f'<div style="border-left:4px solid {color}; padding:10px 12px; margin-bottom:10px; background:#0f172a; color:#e2e8f0; border-radius:4px;">'
            f'<div style="font-size:11px; color:{color}; font-weight:700;">{a["type"]} • {a["ticker"]}</div>'
            f'<div style="font-size:14px; font-weight:700; margin:3px 0;">{a["title"]}</div>'
            f'<div style="font-size:12px; color:#94a3b8;">{a["detail"]}{link_html}</div>'
            f"</div>"
        )

    html_body = (
        '<div style="font-family:Segoe UI,Arial,sans-serif; background:#020617; color:#e2e8f0; padding:18px; border-radius:8px;">'
        f'<h2 style="color:#f59e0b; margin-top:0;">NSE Intelligence Terminal — Live Alerts ({now_str})</h2>'
        + "".join(html_rows)
        + '<p style="font-size:11px; color:#64748b; margin-top:14px;">Sent outbound-only from your local NSE Terminal (zero inbound ports exposed).</p></div>'
    )
    return subject, html_body, "\n".join(text_lines)


def dispatch_new_alerts(
    companies: Dict[str, Dict[str, Any]],
    market_news: Optional[List[Dict[str, str]]] = None,
    send_notifications: bool = True,
    ignore_cooldown: bool = False,
) -> Dict[str, Any]:
    """Run live alert evaluation, filter by cooldown, log to history, and dispatch outbound email/push."""
    cfg = load_alerts_config()
    all_alerts = evaluate_live_alerts(companies, market_news, cfg)
    history = load_alert_history()
    now_ts = time.time()
    cooldown_sec = max(0.5, float(cfg.get("cooldown_hours") or 6)) * 3600.0

    recent_keys = {
        h["key"]
        for h in history
        if (now_ts - float(h.get("sent_epoch") or 0)) < cooldown_sec
    }
    fresh = [a for a in all_alerts if ignore_cooldown or a["key"] not in recent_keys]

    delivery_log: List[str] = []
    if send_notifications and fresh:
        subject, html_body, text_body = format_alerts_digest(fresh)
        if cfg.get("email_enabled"):
            ok, msg = send_email_alert(subject, html_body, text_body, cfg)
            delivery_log.append(f"Email: {msg}")
        if cfg.get("ntfy_enabled") and cfg.get("ntfy_topic"):
            ok, msg = send_ntfy_push(subject, "\n".join(a["title"] for a in fresh[:5]), fresh[0].get("url", ""), cfg)
            delivery_log.append(f"ntfy: {msg}")

        # Record in local history
        for a in fresh:
            rec = dict(a)
            rec["sent_epoch"] = now_ts
            rec["delivery"] = "; ".join(delivery_log) or "In-App Only (Email not configured)"
            history.insert(0, rec)
        _save_alert_history(history)

    return {
        "scanned_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S EAT"),
        "total_active_alerts": len(all_alerts),
        "new_alerts_count": len(fresh),
        "alerts": all_alerts,
        "new_alerts": fresh,
        "delivery": delivery_log,
    }
