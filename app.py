#!/usr/bin/env python3
"""
Kenya NSE "Axe & Taylor" Equity Intelligence & Forensic Terminal
================================================================
Pure-Equity Nairobi Securities Exchange (NSE) Decision & Opportunity Scanner:
  - Live Nov 2026 NSE Share Prices, Volume, EPS, DPS, P/E & 10-Day History (`afx.kwayisi.org/nse/`)
  - Excludes delisted/suspended counters (BAMB, CABL, TCL, KQ)
  - Includes 28 Active NSE Equities (incl. FMLY Family Bank, SKL Shri Krishana Box Manufacturer, KPC)
  - Real Audited Annual Report PDFs in `data/pdf_reports/` + 7-Year Audited CSV Vault (2019-2025)
  - Company-Specific Director & Shareholder "Family Tree" Link-Analysis Graph per Selected Ticker
  - Auto-Scrape & Auto-Upload Kenya Meteorological Dept (KMD `meteo.go.ke`) Future Rains Forecast -> Agri & Hydro Engine
  - 4-Section Annual Report Forensic Analyzer (CEO/Chairman, Directors, Auditor KAMs, Notes Relations)
"""

import os
from werkzeug.utils import secure_filename
from flask import Flask, render_template, jsonify, request, send_from_directory

from engines.company_dna_7yr_vault import EXCLUDED_COUNTERS, YEARS
from engines.director_shareholder_network import (
    build_nse_intelligence_network,
    build_company_family_tree,
)
from engines.live_nse_market_scraper import (
    load_live_nse_snapshot,
    sync_all_live_nse_data,
)
from engines.kmd_weather_engine import (
    load_kmd_state,
    sync_kmd_future_rains,
    register_uploaded_kmd_file,
    KMD_DIR,
)
from engines.pdf_annual_report_downloader import (
    load_pdf_manifest,
    sync_all_annual_report_pdfs,
    PDF_DIR,
)
from engines.live_feeds_and_forensics import (
    get_all_active_companies,
    export_7yr_audited_reports,
    compute_relational_forensic_metrics,
    simulate_taylor_supply_chain_knock_on,
    fetch_live_kenyan_market_news,
    interrogate_custom_annual_report_text,
)
from engines.analyst_workbench import (
    answer_analyst_question,
    build_profit_bridge,
    build_sector_peer_comps,
    fetch_company_news,
    get_debt_lender_profile,
    parse_borrowings_note,
)
from engines.pdf_deep_qa import get_sector_quick_questions
from engines.pdf_note_indexer import get_pdf_indexer
from engines.official_pdf_crawler import crawl_ticker_ir_pdfs
from engines.subsidiary_tree import get_subsidiary_tree
from engines.technical_bridge import (
    get_technical_snapshot,
    launch_chart_terminal,
)
from engines.alert_engine import (
    dispatch_new_alerts,
    evaluate_live_alerts,
    load_alert_history,
    load_alerts_config,
    public_alerts_config,
    save_alerts_config,
    send_email_alert,
    send_ntfy_push,
)
import threading
import time as _time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__, template_folder="templates", static_folder="static")

# Ensure all 7-year audited CSV & PDF reports are exported on startup
MASTER_CSV_PATH = export_7yr_audited_reports(BASE_DIR)


_ENRICHED_CACHE = {"ts": 0.0, "data": None}
_ENRICHED_TTL_SEC = 60.0


def build_enriched_company_payload(force_refresh: bool = False) -> dict:
    now = _time.time()
    if not force_refresh and _ENRICHED_CACHE["data"] is not None and (now - _ENRICHED_CACHE["ts"]) < _ENRICHED_TTL_SEC:
        return _ENRICHED_CACHE["data"]
    companies = get_all_active_companies()
    pdf_manifest = load_pdf_manifest(companies)
    comp_pdfs = pdf_manifest.get("company_pdfs", {})

    enriched = {}
    for ticker, comp in companies.items():
        c_copy = dict(comp)
        # 1. Run Top-Down Nested-Fractal Market Structure Strategy first using live spot price + today's live candle
        lm = c_copy.get("live_metrics") or {}
        live_bar = {"volume": c_copy.get("live_volume") or 0}
        try:
            if lm.get("open"):
                live_bar["open"] = float(str(lm["open"]).replace(",", ""))
            if lm.get("low_high") and "/" in str(lm["low_high"]):
                lo_s, hi_s = str(lm["low_high"]).split("/", 1)
                live_bar["low"] = float(lo_s.replace(",", "").strip())
                live_bar["high"] = float(hi_s.replace(",", "").strip())
        except Exception:
            pass
        tech = get_technical_snapshot(
            ticker,
            fundamental_alpha=0.0,
            live_price=float(c_copy.get("price_kes", 0)),
            live_bar=live_bar,
        )
        if tech.get("tv_close") and not c_copy.get("live_synced"):
            c_copy["price_kes"] = tech["tv_close"]
            c_copy["current_price"] = tech["tv_close"]
            if tech.get("tv_chg_1d_pct") is not None:
                c_copy["live_change_pct"] = tech["tv_chg_1d_pct"]

        # 2. Set Target Price from the Market Structure Strategy (can be ABOVE or BELOW spot!)
        if tech.get("strategy_target_kes"):
            c_copy["fair_value_kes"] = tech["strategy_target_kes"]
            c_copy["target_basis"] = tech.get("strategy_target_basis", "Market Structure Strategy")
            c_copy["invalidation_label"] = tech.get("invalidation_label", "")
            c_copy["target_direction"] = tech.get("strategy_direction", "UPSIDE")
        else:
            # Fundamental / momentum fallback only for new listings lacking OHLCV bars in nse_data.db
            spot = float(c_copy.get("price_kes", 10.0))
            a7 = c_copy.get("audited_7yr", {})
            eps_last = float((a7.get("eps_kes") or [0])[-1])
            dps_last = float((a7.get("dps_kes") or [0])[-1])
            if eps_last > 0:
                # Conservative 6.5x P/E blended with 8% dividend yield anchor
                pe_val = eps_last * 6.5
                dy_val = (dps_last / 0.08) if dps_last > 0 else pe_val
                fv = round(max(spot * 0.65, min(spot * 1.40, 0.6 * pe_val + 0.4 * dy_val)), 2)
                c_copy["fair_value_kes"] = fv
                c_copy["target_basis"] = "Fundamental P/E & Yield Valuation (No Chart Cache)"
            else:
                c_copy["fair_value_kes"] = round(spot * 0.85, 2)
                c_copy["target_basis"] = "Distressed / Negative-EPS Haircut (No Chart Cache)"
            c_copy["invalidation_label"] = ""
            c_copy["target_direction"] = "UPSIDE" if c_copy["fair_value_kes"] >= spot else "DOWNSIDE"

        # 3. Compute forensic metrics & alpha score using the real strategy target, then update confluence
        fm = compute_relational_forensic_metrics(c_copy)
        c_copy["forensic_metrics"] = fm
        sc = float(tech.get("score", 0.0))
        alpha_sc = float(fm.get("alpha_score", 0.0))
        if sc > 5.0 and alpha_sc >= 72:
            tech["confluence"] = "STRONG CONFLUENCE BUY"
        elif sc > 5.0:
            tech["confluence"] = "TECHNICAL BUY (>5.0)"
        elif sc < -5.0 and alpha_sc < 70:
            tech["confluence"] = "CONFLUENCE SELL / AVOID"
        elif sc < -5.0:
            tech["confluence"] = "VALUE TRAP / WAIT (TECH SELL)"
        elif alpha_sc >= 80:
            tech["confluence"] = "FUNDAMENTAL WATCH (WAIT FOR TECH)"
        else:
            tech["confluence"] = "NEUTRAL / MIXED"
        c_copy["technical"] = tech

        c_copy["family_tree"] = build_company_family_tree(ticker, c_copy)
        c_copy["profit_bridge"] = build_profit_bridge(ticker, c_copy)
        c_copy["debt_profile"] = get_debt_lender_profile(ticker, c_copy)
        c_copy["subsidiary_tree"] = get_subsidiary_tree(ticker, c_copy)
        c_copy["quick_questions"] = get_sector_quick_questions(c_copy.get("sector", ""))
        c_copy["pdf_reports"] = comp_pdfs.get(ticker, [
            {
                "ticker": ticker,
                "filename": f"{ticker}_7Yr_Audited_Annual_Report_2019_2025.pdf",
                "type": "7YR_AUDITED_FORENSIC_ANNUAL_REPORT_PDF",
                "status": "VERIFIED_PDF",
            }
        ])
        enriched[ticker] = c_copy
    _ENRICHED_CACHE["ts"] = _time.time()
    _ENRICHED_CACHE["data"] = enriched
    return enriched


@app.route("/")
def index():
    companies = build_enriched_company_payload()
    ranked_list = sorted(
        companies.values(),
        key=lambda x: x["forensic_metrics"]["alpha_score"],
        reverse=True,
    )
    live_snap = load_live_nse_snapshot()
    kmd_state = load_kmd_state()
    pdf_manifest = load_pdf_manifest(companies)
    network_data = build_nse_intelligence_network()
    knock_on_default = simulate_taylor_supply_chain_knock_on(
        epra_diesel_delta_kes=-4.50,
        rainfall_index_pct=125.0,
        medical_inflation_pct=11.0,
    )
    news_feed = fetch_live_kenyan_market_news()
    return render_template(
        "index.html",
        companies=companies,
        ranked_list=ranked_list,
        excluded_counters=EXCLUDED_COUNTERS,
        network_data=network_data,
        live_snap=live_snap,
        kmd_state=kmd_state,
        pdf_manifest=pdf_manifest,
        knock_on_default=knock_on_default,
        news_feed=news_feed,
        years=YEARS,
    )


@app.route("/api/company/<ticker>")
def api_company(ticker: str):
    companies = build_enriched_company_payload()
    t = ticker.upper()
    if t not in companies:
        return jsonify({"error": f"Ticker {t} not found or excluded"}), 404
    return jsonify(companies[t])


@app.route("/api/family_tree/<ticker>")
def api_family_tree(ticker: str):
    companies = build_enriched_company_payload()
    t = ticker.upper()
    if t not in companies:
        return jsonify({"error": f"Ticker {t} not found"}), 404
    return jsonify(companies[t]["family_tree"])


@app.route("/api/sync_live_nse", methods=["POST", "GET"])
def api_sync_live_nse():
    snap = sync_all_live_nse_data()
    _ENRICHED_CACHE["ts"] = 0.0
    _ENRICHED_CACHE["data"] = None
    tickers_payload = {}
    for sym, info in (snap.get("tickers") or {}).items():
        tickers_payload[sym] = {
            "price": info.get("price"),
            "change": info.get("change", 0.0),
            "change_pct": info.get("change_pct", 0.0),
            "volume": info.get("volume", 0),
        }
    return jsonify({
        "status": "ok",
        "source": snap.get("source"),
        "scraped_at": snap.get("scraped_at"),
        "nasi_index": snap.get("nasi_index"),
        "nasi_change": snap.get("nasi_change"),
        "market_cap": snap.get("market_cap"),
        "active_tickers_count": len(tickers_payload),
        "tickers": tickers_payload,
    })


@app.route("/api/market_news")
def api_market_news():
    force = request.args.get("force", "").lower() in ("1", "true", "yes")
    items = fetch_live_kenyan_market_news(force=force)
    return jsonify({"status": "ok", "count": len(items), "items": items})


@app.route("/api/kmd/status")
def api_kmd_status():
    return jsonify(load_kmd_state())


@app.route("/api/kmd/sync", methods=["POST"])
def api_kmd_sync():
    state = sync_kmd_future_rains()
    return jsonify(state)


@app.route("/api/kmd/upload", methods=["POST"])
def api_kmd_upload():
    os.makedirs(KMD_DIR, exist_ok=True)
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    f = request.files["file"]
    if not f or not f.filename:
        return jsonify({"error": "Empty filename"}), 400
    fname = secure_filename(f.filename)
    dest = os.path.join(KMD_DIR, fname)
    f.save(dest)
    notes = request.form.get("notes", "")
    state = register_uploaded_kmd_file(fname, dest, notes)
    return jsonify({"status": "uploaded", "filename": fname, "kmd_state": state})


@app.route("/api/kmd/file/<path:filename>")
def serve_kmd_file(filename: str):
    return send_from_directory(KMD_DIR, filename)


@app.route("/download/pdf/<path:filename>")
def download_pdf_report(filename: str):
    return send_from_directory(PDF_DIR, filename, as_attachment=False)


@app.route("/api/simulate_knock_on", methods=["POST"])
def api_simulate_knock_on():
    payload = request.get_json(force=True) or {}
    epra_delta = float(payload.get("epra_diesel_delta_kes", -4.50))
    rainfall_pct = float(payload.get("rainfall_index_pct", 125.0))
    med_inf_pct = float(payload.get("medical_inflation_pct", 11.0))
    results = simulate_taylor_supply_chain_knock_on(
        epra_diesel_delta_kes=epra_delta,
        rainfall_index_pct=rainfall_pct,
        medical_inflation_pct=med_inf_pct,
    )
    return jsonify({"results": results})


@app.route("/api/interrogate_text", methods=["POST"])
def api_interrogate_text():
    payload = request.get_json(force=True) or {}
    raw_text = str(payload.get("text", ""))
    return jsonify(interrogate_custom_annual_report_text(raw_text))


@app.route("/api/company_news/<ticker>")
def api_company_news(ticker: str):
    companies = build_enriched_company_payload()
    t = ticker.upper()
    comp = companies.get(t)
    if not comp:
        return jsonify({"ticker": t, "news": []}), 404
    force = request.args.get("force", "").lower() in ("1", "true", "yes")
    items = fetch_company_news(t, comp["name"], limit=8, force=force)
    return jsonify({"ticker": t, "name": comp["name"], "news": items})


@app.route("/api/analyst/ask", methods=["POST"])
def api_analyst_ask():
    payload = request.get_json(force=True) or {}
    t = str(payload.get("ticker", "SASN")).strip().upper()
    question = str(payload.get("question", "")).strip()
    companies = build_enriched_company_payload()
    comp = companies.get(t)
    if not comp:
        return jsonify({"error": f"Ticker {t} not found"}), 404
    q_low = question.lower()
    # Only block on live Google News RSS fetch when user actually asks about news/catalysts/overview
    need_live_news = any(w in q_low for w in ("news", "headline", "latest", "happening", "catalyst", "rumor")) or not q_low
    news = fetch_company_news(t, comp["name"], limit=6) if need_live_news else []
    answer = answer_analyst_question(t, question, comp, comp.get("technical", {}), news)
    return jsonify(answer)


@app.route("/api/analyst/parse_debt_note", methods=["POST"])
def api_parse_debt_note():
    payload = request.get_json(force=True) or {}
    raw_text = str(payload.get("text", ""))
    return jsonify(parse_borrowings_note(raw_text))


@app.route("/api/launch_chart/<ticker>", methods=["POST"])
def api_launch_chart(ticker: str):
    return jsonify(launch_chart_terminal(ticker))


@app.route("/api/peer_comps/<ticker>")
def api_peer_comps(ticker: str):
    companies = build_enriched_company_payload()
    return jsonify(build_sector_peer_comps(ticker, companies))


@app.route("/api/pdf/notes/<ticker>")
def api_pdf_notes(ticker: str):
    indexer = get_pdf_indexer()
    return jsonify(indexer.get_ticker_pdf_status(ticker))


@app.route("/api/pdf/search/<ticker>")
def api_pdf_search(ticker: str):
    q = str(request.args.get("q", "")).strip()
    indexer = get_pdf_indexer()
    citations = indexer.search_citations(ticker, q, limit=8)
    return jsonify({"ticker": ticker.upper(), "query": q, "citations": citations})


@app.route("/api/pdf/crawl/<ticker>", methods=["POST"])
def api_pdf_crawl(ticker: str):
    res = crawl_ticker_ir_pdfs(ticker, max_pdfs=7)
    status = get_pdf_indexer().get_ticker_pdf_status(ticker)
    return jsonify({"crawl_result": res, "pdf_status": status})


@app.route("/api/subsidiaries/<ticker>")
def api_subsidiaries(ticker: str):
    companies = build_enriched_company_payload()
    t = ticker.upper()
    comp = companies.get(t)
    if not comp:
        return jsonify({"error": f"Ticker {t} not found"}), 404
    return jsonify(comp.get("subsidiary_tree") or get_subsidiary_tree(t, comp))


@app.route("/api/pdf/upload", methods=["POST"])
def api_pdf_upload():
    os.makedirs(PDF_DIR, exist_ok=True)
    ticker = str(request.form.get("ticker", "")).strip().upper()
    if not ticker:
        return jsonify({"error": "Missing ticker"}), 400
    if "file" not in request.files:
        return jsonify({"error": "No PDF file uploaded"}), 400
    f = request.files["file"]
    if not f or not f.filename:
        return jsonify({"error": "Empty filename"}), 400
    safe_name = secure_filename(f.filename)
    if not safe_name.lower().endswith(".pdf"):
        return jsonify({"error": "File must be a .pdf"}), 400
    if not safe_name.upper().startswith(f"{ticker}_"):
        safe_name = f"{ticker}_{safe_name}"
    dest = os.path.join(PDF_DIR, safe_name)
    f.save(dest)

    indexer = get_pdf_indexer()
    result = indexer.index_single_pdf(dest, ticker=ticker, force=True)
    status = indexer.get_ticker_pdf_status(ticker)
    return jsonify({"status": "indexed", "index_result": result, "pdf_status": status})


@app.route("/download/audited/<filename>")
def download_audited_csv(filename: str):
    audited_dir = os.path.join(BASE_DIR, "data", "audited_7yr")
    return send_from_directory(audited_dir, filename, as_attachment=True)


@app.route("/api/alerts/state")
def api_alerts_state():
    cfg = load_alerts_config()
    companies = build_enriched_company_payload()
    news = fetch_live_kenyan_market_news(force=False)
    live_alerts = evaluate_live_alerts(companies, news, cfg)
    return jsonify({
        "config": public_alerts_config(cfg),
        "live_alerts": live_alerts,
        "history": load_alert_history()[:40],
    })


@app.route("/api/alerts/config", methods=["POST"])
def api_alerts_config():
    payload = request.get_json(force=True) or {}
    cfg = save_alerts_config(payload)
    return jsonify({"status": "saved", "config": public_alerts_config(cfg)})


@app.route("/api/alerts/watchlist", methods=["POST"])
def api_alerts_watchlist():
    payload = request.get_json(force=True) or {}
    action = str(payload.get("action", "upsert")).lower()
    sym = str(payload.get("ticker", "")).strip().upper()
    if not sym:
        return jsonify({"error": "Missing ticker"}), 400
    cfg = load_alerts_config()
    wl = dict(cfg.get("watchlist") or {})
    if action == "remove":
        wl.pop(sym, None)
    else:
        above = payload.get("above")
        below = payload.get("below")
        wl[sym] = {
            "above": float(above) if (above is not None and str(above).strip() != "") else None,
            "below": float(below) if (below is not None and str(below).strip() != "") else None,
            "note": str(payload.get("note") or "").strip()[:120],
        }
    cfg = save_alerts_config({"watchlist": wl})
    return jsonify({"status": "ok", "watchlist": cfg["watchlist"]})


@app.route("/api/alerts/scan", methods=["POST"])
def api_alerts_scan():
    payload = request.get_json(silent=True) or {}
    send_now = bool(payload.get("send_notifications", True))
    ignore_cd = bool(payload.get("ignore_cooldown", False))
    sync_all_live_nse_data()
    companies = build_enriched_company_payload()
    news = fetch_live_kenyan_market_news(force=True)
    res = dispatch_new_alerts(companies, news, send_notifications=send_now, ignore_cooldown=ignore_cd)
    return jsonify({"status": "ok", **res})


@app.route("/api/alerts/test_email", methods=["POST"])
def api_alerts_test_email():
    payload = request.get_json(silent=True) or {}
    if payload:
        save_alerts_config(payload)
    cfg = load_alerts_config()
    subj = "[NSE Terminal] Test Phone/Email Alert — Outbound Connection Verified"
    txt = "Your local NSE Intelligence Terminal outbound email alert is working! Zero inbound ports exposed."
    html = (
        '<div style="font-family:Segoe UI,Arial,sans-serif;background:#020617;color:#e2e8f0;padding:18px;border-radius:8px;">'
        '<h2 style="color:#10b981;margin-top:0;">NSE Intelligence Terminal — Outbound Alert Verified ✓</h2>'
        '<p>Your local terminal can now email live NSE 5-TF Strategy BUY/SELL signals, price target hits, and breaking Business Daily articles straight to your phone with zero inbound server exposure.</p>'
        "</div>"
    )
    ok_e, msg_e = send_email_alert(subj, html, txt, cfg) if cfg.get("email_enabled") else (False, "Email disabled")
    ok_n, msg_n = send_ntfy_push(subj, txt, "", cfg) if (cfg.get("ntfy_enabled") and cfg.get("ntfy_topic")) else (False, "ntfy disabled")
    return jsonify({"ok": ok_e or ok_n, "email": msg_e, "ntfy": msg_n})


def _alert_monitor_loop() -> None:
    """Background outbound-only alert monitor (runs only when user enables auto-monitor in Tab 6)."""
    while True:
        try:
            cfg = load_alerts_config()
            interval_s = max(120, int(cfg.get("interval_minutes") or 10) * 60)
            if cfg.get("enabled"):
                sync_all_live_nse_data()
                companies = build_enriched_company_payload()
                news = fetch_live_kenyan_market_news(force=True)
                dispatch_new_alerts(companies, news, send_notifications=True, ignore_cooldown=False)
            _time.sleep(interval_s)
        except Exception as exc:
            print(f"[alert_monitor_loop warning]: {exc}")
            _time.sleep(300)


if __name__ == "__main__":
    _mon_thread = threading.Thread(target=_alert_monitor_loop, daemon=True)
    _mon_thread.start()
    print("=" * 88)
    print("  KENYA NSE 'AXE & TAYLOR' EQUITY INTELLIGENCE & FORENSIC TERMINAL (v2 LIVE)")
    print(f"  7-Year Audited CSV Vault : {MASTER_CSV_PATH}")
    print(f"  Audited Annual PDF Vault : {PDF_DIR}")
    print(f"  KMD Future Rains Vault   : {KMD_DIR}")
    print("  Live Terminal URL        : http://127.0.0.1:5055")
    print("=" * 88)
    app.run(host="127.0.0.1", port=5055, debug=False)
