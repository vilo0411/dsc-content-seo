#!/usr/bin/env python3
"""Live VN market data for SEO articles: fetch anchors, verify claims.

Why this exists: `slop_check.py` can tell that a sentence has no verifiable anchor,
but it cannot tell whether an anchor is TRUE or STALE. This script closes that gap.
It is the only networked script in the writing pipeline - `qa_lint.py` and
`slop_check.py` stay offline and deterministic.

Usage:
    python scripts/market_facts.py --brief [--tickers VCB,HPG] [--days 60]
    python scripts/market_facts.py --ticker VCB [--days 120]
    python scripts/market_facts.py --index VNINDEX [--years 2022,2026]
    python scripts/market_facts.py --verify <file.md> [--json]
    python scripts/market_facts.py --refresh        # bust the 24h cache
    python scripts/market_facts.py --ingest <file.json|-> --symbol PNJ [--code BUSINESS_RESULT]
    python scripts/market_facts.py --ticker HPG --rsi [--days 365]   # real RSI examples

Data source: dchart-api.vndirect.com.vn (unofficial public endpoint, no key).
            iboard-query.ssi.com.vn for the listed-symbol list.
Both are best-effort: on failure the script exits 3 and callers must continue
without market data rather than block the pipeline.

DNSE MCP (agent-side only - scripts cannot call MCP): the agent calls a DNSE tool and
pipes the JSON response into --ingest. Supported responses:
    financial_get_index       -> fundamentals (EPS, BVPS, ROE, ROA, D/E ...) shown by --brief,
                                 checked by --verify (FACT-fundamental, MINOR)
    financial_get_business_result (+ --code) -> quarterly/yearly KPI series shown by --brief
    market_get_overview (--symbol VNINDEX) -> VN-Index P/E history + 10y mean, sentiment;
                                 --brief block, --verify checks "P/E VN-Index ... lần"
    price_get_history         -> daily OHLCV, used before the VNDirect endpoint while fresh
                                 and as a fallback (<= 7 days old) when that endpoint is down
DNSE is a competing broker: its numbers are for fact-finding only. Articles cite the
primary source (HOSE / company financial statements), never DNSE.

Exit:   0 = OK / no claim errors   1 = claim mismatch found   2 = usage
        3 = data source unreachable (soft failure, do not block)
"""

from __future__ import annotations

import argparse
import json
import re
import socket
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import ROOT, setup_utf8, read_text, PROJECT_CACHE  # noqa: E402

setup_utf8()

CACHE = PROJECT_CACHE / "market-cache.json"
CACHE_TTL = 24 * 3600
SYMBOL_TTL = 7 * 24 * 3600
FUND_TTL = 100 * 24 * 3600      # fundamentals move with each quarterly report
DNSE_STALE_OK = 7 * 24 * 3600   # max age of DNSE prices used as fallback
FUND_TOLERANCE = 0.10           # TTM ratios drift; a rounded claim within 10% is fine
TIMEOUT = 15

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "vi,en;q=0.9",
    "Referer": "https://dchart.vndirect.com.vn/",
    "Origin": "https://dchart.vndirect.com.vn",
}
HIST_URL = "https://dchart-api.vndirect.com.vn/dchart/history?symbol={sym}&resolution=D&from={frm}&to={to}"
BOARD_URL = "https://iboard-query.ssi.com.vn/stock/exchange/{ex}"

INDEXES = {"VNINDEX", "VN30", "HNX", "HNXINDEX", "UPCOM", "VN100"}
# Static market structure - true regardless of date, safe for evergreen copy.
STRUCTURAL = [
    "Biên độ dao động mỗi phiên: HOSE 7%, HNX 10%, UPCoM 15%",
    "Chu kỳ thanh toán T+2",
    "Lô giao dịch tối thiểu trên HOSE: 100 cổ phiếu",
    "Phiên khớp lệnh định kỳ: ATO 9h00-9h15, ATC 14h30-14h45 (HOSE)",
]

# Tolerance when checking a rounded claim ("vùng 1.500 điểm") against real data.
ROUND_TOLERANCE = 0.04
STALE_MONTHS = 18


# --------------------------- cache ---------------------------
def load_cache() -> dict:
    if CACHE.exists():
        try:
            return json.loads(CACHE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    return {"hist": {}, "symbols": {}}


def save_cache(c: dict) -> None:
    CACHE.write_text(json.dumps(c, ensure_ascii=False), encoding="utf-8")


def fresh(entry: dict, ttl: int) -> bool:
    return bool(entry) and (time.time() - entry.get("_at", 0)) < ttl


# --------------------------- fetch ---------------------------
class SourceDown(Exception):
    pass


def _get(url: str) -> bytes:
    socket.setdefaulttimeout(TIMEOUT)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as r:
            return r.read()
    except (urllib.error.URLError, urllib.error.HTTPError, socket.error, OSError) as e:
        raise SourceDown(f"{type(e).__name__}: {e}") from e


def history(sym: str, days: int = 60, cache: dict | None = None, refresh: bool = False) -> dict:
    """Daily OHLCV for a symbol or index. Returns {t,o,h,l,c,v} lists."""
    cache = cache if cache is not None else load_cache()
    key = f"{sym.upper()}:{days}"
    hit = cache["hist"].get(key)
    if not refresh and fresh(hit, CACHE_TTL):
        return hit["data"]
    dn = cache.get("dnse_hist", {}).get(sym.upper())
    if not refresh and fresh(dn, CACHE_TTL):
        return _slice_days(dn["data"], days)
    to = int(time.time())
    frm = to - 86400 * max(days, 7)
    try:
        raw = json.loads(_get(HIST_URL.format(sym=sym.upper(), frm=frm, to=to)))
    except SourceDown:
        if fresh(dn, DNSE_STALE_OK):
            return _slice_days(dn["data"], days)
        raise
    if not raw.get("t"):
        raise SourceDown(f"không có dữ liệu cho {sym}")
    cache["hist"][key] = {"_at": time.time(), "data": raw}
    save_cache(cache)
    return raw


def _slice_days(raw: dict, days: int) -> dict:
    """Last `days` calendar days of a {t,o,h,l,c,v} series, tagged with its source."""
    cut = time.time() - 86400 * max(days, 7)
    idx = [i for i, ts in enumerate(raw["t"]) if ts >= cut] or list(range(len(raw["t"])))
    out = {k: [raw[k][i] for i in idx] for k in "tohlcv" if k in raw}
    out["_src"] = "DNSE"
    return out


def history_range(sym: str, y0: int, y1: int) -> dict:
    """Daily OHLCV between 1/1/y0 and 1/1/y1 (dchart rejects very long spans)."""
    frm = int(datetime(y0, 1, 1, tzinfo=timezone.utc).timestamp())
    to = int(datetime(y1, 1, 1, tzinfo=timezone.utc).timestamp())
    raw = json.loads(_get(HIST_URL.format(sym=sym.upper(), frm=frm, to=to)))
    if not raw.get("t"):
        raise SourceDown(f"không có dữ liệu {sym} {y0}-{y1}")
    return raw


def listed_symbols(cache: dict | None = None, refresh: bool = False) -> set[str]:
    """All symbols currently on HOSE/HNX/UPCOM (for spotting invented tickers)."""
    cache = cache if cache is not None else load_cache()
    hit = cache["symbols"]
    if not refresh and fresh(hit, SYMBOL_TTL):
        return set(hit["data"])
    out: set[str] = set()
    for ex in ("hose", "hnx", "upcom"):
        try:
            raw = json.loads(_get(BOARD_URL.format(ex=ex)))
        except SourceDown:
            continue
        for row in raw.get("data", []):
            s = (row.get("ss") or row.get("stockSymbol") or row.get("symbol") or "").strip().upper()
            if re.fullmatch(r"[A-Z0-9]{3}", s):
                out.add(s)
    if not out:
        raise SourceDown("không lấy được danh sách mã niêm yết")
    cache["symbols"] = {"_at": time.time(), "data": sorted(out)}
    save_cache(cache)
    return out


# --------------------------- summarise ---------------------------
def d(ts: int) -> str:
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%d/%m/%Y")


def month_of(ts: int) -> tuple[int, int]:
    x = datetime.fromtimestamp(ts, timezone.utc)
    return x.month, x.year


def summarise(sym: str, raw: dict) -> dict:
    c, h, l, v, t = raw["c"], raw["h"], raw["l"], raw["v"], raw["t"]
    n = len(c)
    hi = max(range(n), key=lambda i: h[i])
    lo = min(range(n), key=lambda i: l[i])
    return {
        "symbol": sym.upper(),
        "sessions": n,
        "from": d(t[0]),
        "to": d(t[-1]),
        "last_close": c[-1],
        "change_pct": (c[-1] / c[0] - 1) * 100 if c[0] else 0.0,
        "high": h[hi], "high_date": d(t[hi]),
        "low": l[lo], "low_date": d(t[lo]),
        "last_volume": v[-1],
        "avg_volume_20": sum(v[-20:]) / len(v[-20:]) if v else 0,
        "source": raw.get("_src", "VNDirect"),
    }


def fmt_summary(s: dict) -> str:
    return (f"{s['symbol']:9} {s['sessions']:>3} phiên {s['from']}→{s['to']} · "
            f"đóng cửa {s['last_close']:,.2f} ({s['change_pct']:+.1f}%) · "
            f"cao {s['high']:,.2f} ({s['high_date']}) · thấp {s['low']:,.2f} ({s['low_date']}) · "
            f"KLGD phiên cuối {s['last_volume']:,.0f}, bình quân 20 phiên {s['avg_volume_20']:,.0f}"
            + (f" [{s['source']}]" if s.get("source", "VNDirect") != "VNDirect" else ""))


# --------------------------- DNSE MCP ingest ---------------------------
# (key in financial_get_index, label, kind). kind: pct = ratio x100 · pct100 = already %
# · vnd = đồng/cổ phiếu · x = multiple · num = plain number.
FUND_FIELDS = [
    ("eps", "EPS (4 quý gần nhất)", "vnd"),
    ("bookValue", "Giá trị sổ sách/cổ phiếu", "vnd"),
    ("pe", "P/E", "x"),
    ("pb", "P/B", "x"),
    ("roe", "ROE", "pct"),
    ("roa", "ROA", "pct"),
    ("grossMargin", "Biên lợi nhuận gộp", "pct"),
    ("debtEquityRatio", "Nợ/Vốn chủ sở hữu", "x"),
    ("dividendYield", "Tỷ suất cổ tức", "pct"),
    ("beta", "Beta", "num"),
    ("foreignHoldingRatio", "Sở hữu nước ngoài", "pct100"),
    ("nplRatio", "Tỷ lệ nợ xấu", "pct"),
    ("netInterestMargin", "NIM", "pct"),
    ("casaRatio", "CASA", "pct"),
]


def _unwrap(obj):
    return obj["data"] if isinstance(obj, dict) and "data" in obj and "disclaimer" in obj else obj


def ingest(text: str, sym: str, code: str | None) -> str:
    """Store one DNSE MCP response in the market cache. Returns a one-line receipt."""
    sym = sym.upper()
    try:
        data = _unwrap(json.loads(text))
    except json.JSONDecodeError as e:
        raise ValueError(f"không đọc được JSON: {e}") from e
    if not isinstance(data, dict):
        raise ValueError("JSON không phải object - dán nguyên response của tool DNSE")
    cache = load_cache()
    now = time.time()
    if data.get("t") and data.get("c"):
        cache.setdefault("dnse_hist", {})[sym] = {
            "_at": now, "data": {k: data[k] for k in "tohlcv" if k in data}}
        save_cache(cache)
        return f"{sym}: {len(data['t'])} phiên giá ({d(data['t'][0])}→{d(data['t'][-1])})"
    if isinstance(data.get("indexes"), dict):
        vals = {}
        for k, v in data["indexes"].items():
            x = v.get("value") if isinstance(v, dict) else v
            if isinstance(x, (int, float)) and not isinstance(x, bool):
                vals[k] = x
        if not vals:
            raise ValueError("response financial_get_index không có giá trị số nào")
        cache.setdefault("fund", {}).setdefault(sym, {})["index"] = {
            "_at": now, "company_type": data.get("companyType"), "values": vals}
        save_cache(cache)
        return f"{sym}: {len(vals)} chỉ số tài chính ({data.get('companyType') or 'không rõ loại DN'})"
    if isinstance(data.get("valuations"), dict) or isinstance(data.get("mentalities"), dict):
        val, men = data.get("valuations") or {}, data.get("mentalities") or {}
        hist = [(h["tradingDate"][:10], h["pe"]) for h in val.get("peHistory", [])
                if isinstance(h, dict) and isinstance(h.get("pe"), (int, float))]
        html = (data.get("assessments") or {}).get("htmlContent", "")
        text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()
        cache["market"] = {"_at": now, "pe_history": hist,
                           "pe_avg_10y": val.get("peAverage10Years"),
                           "pe_std_10y": val.get("standardDeviation10Years"),
                           "mentality": {k: men.get(k) for k in
                                         ("currentSession", "previousSession",
                                          "fiveSessionsAgo", "twentySessionsAgo")},
                           "mentality_date": (men.get("tradingDate") or "")[:10],
                           "assessment": text}
        save_cache(cache)
        return f"thị trường: P/E VN-Index {len(hist)} mốc, tâm lý {men.get('currentSession')}"
    res = data.get("result")
    if isinstance(res, dict) and res.get("x") and isinstance(res.get("data"), list):
        code = (code or "BUSINESS_RESULT").upper()
        series = {s.get("label", f"#{i}"): s.get("y", []) for i, s in enumerate(res["data"])}
        cache.setdefault("fund", {}).setdefault(sym, {}).setdefault("results", {})[code] = {
            "_at": now, "x": res["x"], "unit": res.get("unit", ""), "series": series}
        save_cache(cache)
        return f"{sym}: {code} {len(series)} chuỗi × {len(res['x'])} kỳ ({res['x'][0]}→{res['x'][-1]})"
    raise ValueError("không nhận ra loại response - hỗ trợ financial_get_index, "
                     "financial_get_business_result, price_get_history, market_get_overview")


def _fmt_val(v: float, kind: str) -> str:
    if kind == "pct":
        return f"{v * 100:,.1f}%"
    if kind == "pct100":
        return f"{v:,.1f}%"
    if kind == "vnd":
        return f"{v:,.0f} đồng"
    if kind == "x":
        return f"{v:,.2f} lần"
    return f"{v:,.2f}"


def fmt_market(cache: dict) -> list[str]:
    """VN-Index valuation + sentiment block from an ingested market_get_overview."""
    m = cache.get("market")
    if not m:
        return ["- chưa có - gọi DNSE MCP `market_get_overview` (không tham số) rồi "
                "`market_facts.py --ingest - --symbol VNINDEX`"]
    tag = " [CŨ]" if time.time() - m["_at"] > 7 * 24 * 3600 else ""
    out = [f"- lấy {datetime.fromtimestamp(m['_at']).strftime('%d/%m/%Y')}{tag}"]
    h = m.get("pe_history") or []
    if h:
        last_d, last = h[-1]
        line = f"- P/E VN-Index {last:,.2f} lần ({last_d})"
        if len(h) > 40:
            line += f" · 1 năm trước {h[0][1]:,.2f} ({h[0][0]})"
        lo, hi = min(h, key=lambda x: x[1]), max(h, key=lambda x: x[1])
        line += f" · thấp nhất {lo[1]:,.2f} ({lo[0]}) · cao nhất {hi[1]:,.2f} ({hi[0]})"
        out.append(line)
        if m.get("pe_avg_10y"):
            out.append(f"- P/E trung bình 10 năm {m['pe_avg_10y']:,.2f} lần, "
                       f"độ lệch chuẩn {m.get('pe_std_10y') or 0:,.2f}")
    me = m.get("mentality") or {}
    if me.get("currentSession") is not None:
        out.append(f"- Điểm tâm lý (thang DNSE, chỉ tham khảo) {me['currentSession']} ({m.get('mentality_date')}) · "
                   f"phiên trước {me.get('previousSession')} · 5 phiên trước {me.get('fiveSessionsAgo')} · "
                   f"20 phiên trước {me.get('twentySessionsAgo')}")
    if m.get("assessment"):
        out.append(f"- Nhận định của DNSE (chỉ là bối cảnh, KHÔNG chép): {m['assessment'][:300]}")
    return out


def rsi_series(close: list[float], n: int = 14) -> list[float | None]:
    """Wilder RSI. None until n+1 closes are available."""
    out: list[float | None] = [None] * len(close)
    if len(close) <= n:
        return out
    gains = [max(close[i] - close[i - 1], 0) for i in range(1, len(close))]
    losses = [max(close[i - 1] - close[i], 0) for i in range(1, len(close))]
    ag, al = sum(gains[:n]) / n, sum(losses[:n]) / n
    for i in range(n, len(close)):
        if i > n:
            ag = (ag * (n - 1) + gains[i - 1]) / n
            al = (al * (n - 1) + losses[i - 1]) / n
        out[i] = 100.0 if al == 0 else 100 - 100 / (1 + ag / al)
    return out


def rsi_report(sym: str, days: int) -> list[str]:
    """RSI(14) today + every entry into the oversold/overbought zone - real examples for articles."""
    raw = history(sym, max(days, 60))
    t, c = raw["t"], raw["c"]
    r = rsi_series(c)
    out = [f"{sym.upper()} RSI(14) theo giá đóng cửa ngày, {d(t[0])}→{d(t[-1])} "
           f"[{raw.get('_src', 'VNDirect')}]"]
    if r[-1] is None:
        return out + ["Chưa đủ dữ liệu (cần > 14 phiên)."]
    out.append(f"- Hiện tại {r[-1]:.1f} ({d(t[-1])}, đóng cửa {c[-1]:,.2f})")
    events = []
    for i in range(1, len(r)):
        if r[i] is None or r[i - 1] is None:
            continue
        for zone, hit in (("quá bán <30", r[i] < 30 <= r[i - 1]), ("quá mua >70", r[i] > 70 >= r[i - 1])):
            if hit:
                # what happened 10 sessions later - illustration only, never a promise
                j = i + 10
                after = (f", 10 phiên sau {(c[j] / c[i] - 1) * 100:+.1f}%" if j < len(c)
                         else ", chưa đủ 10 phiên")
                events.append(f"- {d(t[i])}: vào vùng {zone} (RSI {r[i]:.1f}, giá {c[i]:,.2f}{after})")
    out += events[-8:] or ["- Không có lần nào vào vùng quá mua/quá bán trong khoảng này."]
    out.append("Dùng làm ví dụ minh hoạ: ghi rõ mã, ngày, nguồn giá; không ngụ ý tín hiệu lặp lại "
               "(COMP-past-performance).")
    return out


def fundamentals(sym: str, cache: dict) -> dict | None:
    """Cached DNSE ratios for a ticker, plus P/E & P/B derived from the last close."""
    if sym.upper() == "VNINDEX":
        h = (cache.get("market") or {}).get("pe_history") or []
        return ({"at": cache["market"]["_at"], "company_type": "chỉ số",
                 "values": {"pe": h[-1][1]}, "derived": {}} if h else None)
    ent = cache.get("fund", {}).get(sym.upper(), {}).get("index")
    if not ent:
        return None
    vals = dict(ent["values"])
    derived = {}
    eps, bv, dps = vals.get("eps"), vals.get("bookValue"), vals.get("dividendRatio")
    if ("pe" not in vals or "pb" not in vals) and (eps or bv) or dps:
        try:
            s = summarise(sym, history(sym, 30, cache))
            px = s["last_close"] * 1000  # board prices are quoted in thousand đồng
            if "pe" not in vals and eps and eps > 0:
                vals["pe"] = px / eps
                derived["pe"] = s["to"]
            if "pb" not in vals and bv and bv > 0:
                vals["pb"] = px / bv
                derived["pb"] = s["to"]
            # DNSE's dividendYield uses a stale price; recompute from dividendRatio
            # (% of the 10.000đ par value) and the latest close.
            if dps and px:
                vals["dividendYield"] = dps * 100 / px
                derived["dividendYield"] = s["to"]
        except SourceDown:
            pass
    return {"at": ent["_at"], "company_type": ent.get("company_type"),
            "values": vals, "derived": derived}


def fmt_fundamentals(sym: str, cache: dict) -> list[str]:
    f = fundamentals(sym, cache)
    if f is None:
        return [f"- {sym}: chưa có - gọi DNSE MCP `financial_get_index` rồi "
                f"`market_facts.py --ingest - --symbol {sym}`"]
    age = time.time() - f["at"]
    tag = " [CŨ - lấy lại sau BCTC quý mới]" if age > FUND_TTL else ""
    out = [f"- {sym} ({f['company_type'] or 'không rõ loại DN'}) · lấy "
           f"{datetime.fromtimestamp(f['at']).strftime('%d/%m/%Y')}{tag}"]
    parts = []
    for k, label, kind in FUND_FIELDS:
        if k in f["values"]:
            note = f" (tính từ giá đóng cửa {f['derived'][k]})" if k in f["derived"] else ""
            parts.append(f"{label} {_fmt_val(f['values'][k], kind)}{note}")
    out.append("  " + " · ".join(parts))
    results = cache.get("fund", {}).get(sym.upper(), {}).get("results", {})
    # A YoY fall beyond -100% means the quarter swung to a loss: trailing-4Q EPS still
    # holds the old profitable quarters, so the P/E printed above flatters the stock.
    br = results.get("BUSINESS_RESULT")
    if br:
        ni = next((ys for lb, ys in br["series"].items() if "LNST" in lb.upper()), [])
        lossy = [br["x"][i] for i, y in enumerate(ni) if isinstance(y, (int, float)) and y < -100]
        if lossy and "pe" in f["values"]:
            out.append(f"  ⚠ LNST giảm >100% so cùng kỳ ở {', '.join(lossy)} (khả năng lỗ) — P/E theo EPS "
                       f"4 quý không phản ánh lợi nhuận hiện tại, đừng dùng P/E này làm luận điểm.")
    for code, r in results.items():
        out.append(f"  {code} ({r['unit']}), kỳ {' | '.join(r['x'])}:")
        for label, ys in r["series"].items():
            out.append(f"    {label}: " + " | ".join("—" if y is None else f"{y:,.1f}" for y in ys))
    return out


# --------------------------- claim verification ---------------------------
INDEX_ALIAS = {"vn-index": "VNINDEX", "vnindex": "VNINDEX", "vn index": "VNINDEX",
               "vn30": "VN30", "hnx-index": "HNX", "hnxindex": "HNX"}
# "VN-Index ... 1.500 điểm ... tháng 1/2022"  /  "... năm 2022"
CLAIM_INDEX = re.compile(
    r"(VN-?Index|VN30|HNX-?Index)[^.!?]{0,120}?([\d][\d.,]{2,7})\s*điểm[^.!?]{0,80}?"
    r"(?:ngày\s*\d{1,2}/(\d{1,2})/(20\d{2})"          # ngày DD/MM/YYYY - dạng chính xác nhất
    r"|tháng\s*(\d{1,2})/(20\d{2})"
    r"|năm\s*(20\d{2}))", re.I)
# A 3-letter upper-case token is only a ticker when context says so: in brackets right
# after a proper noun, or right after "mã" / "cổ phiếu". Vietnamese prose also uses the
# bracket form to gloss an English term ("biên lãi ròng (NIM)", "đường lũy thừa (EMA)"),
# so the word before the bracket must start with an explicit upper-case letter (the range
# À-Ỹ would also cover lower-case accented letters) - without that guard every indicator
# acronym in the corpus is reported as an invented ticker. The ticker group stays
# case-SENSITIVE (a global re.I would match "hôm nay" as ticker NAY); only the Vietnamese
# context words are matched case-insensitively.
TICKER = re.compile(
    r"[A-ZĐÁÀẢÃẠÂẤẦẨẪẬĂẮẰẲẴẶÉÈẺẼẸÊẾỀỂỄỆÍÌỈĨỊÓÒỎÕỌÔỐỒỔỖỘƠỚỜỞỠỢÚÙỦŨỤƯỨỪỬỮỰÝỲỶỸỴ][\wÀ-ỹ]*\s*\(([A-Z]{3})\)"
    r"|(?i:mã|cổ phiếu|ticker)\s+(?:[a-zà-ỹ]+\s+){0,2}([A-Z]{3})\b")
TICKER_STOP = {"VND", "USD", "EUR", "JPY", "GBP", "CAD", "SEK", "CHF", "ECB", "BOJ", "FED", "DXY", "ICE", "CEO", "CFO", "GDP", "CPI", "IPO", "NAV", "ROE", "ROA",
               "EPS", "ETF", "FDI", "VAT", "ATO", "ATC", "FAQ", "SEO", "CTA", "API", "PDF",
               "KPI", "VIP", "AND", "THE", "FOR", "OHLC", "RSI", "MACD", "MUA", "BAN", "LC",
               "FA", "TA", "BCTC", "HOSE", "HNX", "VSD", "SSC", "D1", "W1", "CFA", "CPA",
               "AEO", "LTD", "JSC", "PAS", "MNA",
               # technical indicators the corpus glosses in brackets
               "ADX", "EMA", "SMA", "WMA", "OBV", "ATR", "CCI", "MFI", "ROC", "BOP", "DMI",
               "SAR", "CMF", "MDI", "PDI", "VSA", "PSA",
               # accounting / banking metrics
               "NIM", "NPL", "NPM", "EBT", "IRR", "NPV", "CFF", "CFI", "FCF", "COE", "DPS",
               "TER", "AUM", "NCI", "CIR", "LDR", "CAR", "GPM", "OPM", "DSO", "DPO", "SGA",
               "VAS", "IAS", "BEP", "DOL", "DFL", "DTL",
               "NWC", "MOM", "CMO", "PPO", "ROI",
               # foreign exchanges, indices and regulators (not VN-listed by definition)
               "LSE", "TSE", "ASX", "BSE", "SSE", "NSE", "KRX", "SGX", "HKX", "SEC", "FED",
               "FCA", "BLS", "DXY", "SPX", "DJI", "IXC", "MYM", "MES", "MNQ", "CME", "CBO",
               # products, platforms, crypto, misc acronyms used as glosses
               "CCQ", "DCA", "PIN", "OTP", "SMS", "APP", "VFM", "SIP", "PIT", "HSC", "AFL",
               "BTC", "ETH", "XRP", "NFT", "DEX", "CEX", "UPC", "CIC", "PDT", "SOP", "XYZ"}
FUND_ALIAS = {"P/E": "pe", "P/B": "pb", "ROE": "roe", "ROA": "roa", "EPS": "eps"}
# The number must carry the metric's own unit, so "P/B ... 7.000 tỷ đồng" is not a ratio claim.
CLAIM_FUND = re.compile(
    r"\b(?:(P/E|P/B)\b[^.!?\d]{0,40}?(\d[\d.,]*)\s*(?:lần|x)\b"
    r"|(ROE|ROA)\b[^.!?\d]{0,40}?(\d[\d.,]*)\s*%"
    r"|(EPS)\b[^.!?\d]{0,40}?(\d[\d.,]*)\s*(?:đồng|đ)\b)", re.I)
TEMPORAL = re.compile(r"(?:tháng\s*(\d{1,2})/(20\d{2})|quý\s*([1-4])/(20\d{2}))", re.I)


def parse_num(s: str) -> float:
    """Vietnamese number formatting: 1.500,25 -> 1500.25 ; 1.500 -> 1500."""
    s = s.strip()
    if "," in s:
        return float(s.replace(".", "").replace(",", "."))
    if s.count(".") >= 1 and len(s.split(".")[-1]) == 3:
        return float(s.replace(".", ""))
    return float(s)


def month_window(raw: dict, month: int | None, year: int) -> tuple[float, float] | None:
    """(low, high) of the index inside a month, or inside the whole year."""
    idx = [i for i, ts in enumerate(raw["t"])
           if (month_of(ts)[1] == year and (month is None or month_of(ts)[0] == month))]
    if not idx:
        return None
    return min(raw["l"][i] for i in idx), max(raw["h"][i] for i in idx)


def verify_file(path: Path, as_json: bool) -> int:
    text, _ = read_text(path)
    findings: list[dict] = []
    soft: list[str] = []

    # 1. Index level claims tied to a date
    claims = list(CLAIM_INDEX.finditer(text))
    ranges: dict[tuple[str, int], dict] = {}
    for m in claims:
        sym = INDEX_ALIAS.get(m.group(1).lower().replace(" ", ""), "VNINDEX")
        val = parse_num(m.group(2))
        # groups: 3,4 = ngày DD/MM/YYYY · 5,6 = tháng M/YYYY · 7 = năm YYYY
        month = int(m.group(3) or m.group(5)) if (m.group(3) or m.group(5)) else None
        year = int(m.group(4) or m.group(6) or m.group(7))
        key = (sym, year)
        if key not in ranges:
            try:
                ranges[key] = history_range(sym, year, year + 1)
            except SourceDown as e:
                soft.append(f"không kiểm chứng được {sym} {year}: {e}")
                ranges[key] = {}
        raw = ranges[key]
        if not raw:
            continue
        win = month_window(raw, month, year)
        when = f"tháng {month}/{year}" if month else f"năm {year}"
        if win is None:
            findings.append({"check": "FACT-index-nodata", "severity": "MINOR",
                             "message": f"Không có dữ liệu {sym} {when} để kiểm chứng mốc {val:,.0f} điểm"})
            continue
        lo, hi = win
        if not (lo * (1 - ROUND_TOLERANCE) <= val <= hi * (1 + ROUND_TOLERANCE)):
            findings.append({"check": "FACT-index-wrong", "severity": "CRITICAL",
                             "message": (f"{sym} {when} dao động {lo:,.0f}–{hi:,.0f} điểm, "
                                         f"bài viết nêu {val:,.0f} điểm"),
                             "excerpt": m.group(0)[:110]})

    # 2. Ticker sanity - a 3-letter code that is not listed anywhere
    try:
        listed = listed_symbols()
    except SourceDown as e:
        listed = set()
        soft.append(f"không lấy được danh sách mã niêm yết: {e}")
    if listed:
        seen = {g.upper() for m in TICKER.finditer(text) for g in m.groups()
                if g and g.upper() not in TICKER_STOP}
        for t in sorted(seen - listed):
            findings.append({"check": "FACT-ticker", "severity": "MAJOR",
                             "message": f"Mã “{t}” không có trong danh sách niêm yết HOSE/HNX/UPCoM"})

    # 3. Fundamental ratios vs the latest DNSE snapshot (only tickers already ingested).
    #    MINOR: a historical ratio ("ROE năm 2022") legitimately differs from today's TTM,
    #    so sentences carrying a year / quarter are skipped.
    cache = load_cache()
    pats = {t: rf"\b{t}\b" for t in cache.get("fund", {})}
    if cache.get("market"):
        pats["VNINDEX"] = r"\bVN-?Index\b"
    funded = {t for t, p in pats.items() if re.search(p, text, re.I if t == "VNINDEX" else 0)}
    for sent in re.split(r"(?<=[.!?])\s+|\n+", text):
        hits = [t for t in funded if re.search(pats[t], sent, re.I if t == "VNINDEX" else 0)]
        if len(hits) == 1:
            sym = hits[0]
        elif not hits and len(funded) == 1:
            sym = next(iter(funded))
        else:
            continue
        if re.search(r"(?:năm|quý)\s*\d|20[12]\d", sent, re.I):
            continue
        f = fundamentals(sym, cache)
        if not f:
            continue
        for m in CLAIM_FUND.finditer(sent):
            name, num = next((m.group(i), m.group(i + 1)) for i in (1, 3, 5) if m.group(i))
            key = FUND_ALIAS[name.upper()]
            if key not in f["values"]:
                continue
            try:
                val = parse_num(num.rstrip(".,"))
            except ValueError:
                continue
            kind = next(k for fk, _, k in FUND_FIELDS if fk == key)
            real = f["values"][key] * (100 if kind == "pct" else 1)
            if real and abs(val - real) / abs(real) > FUND_TOLERANCE:
                findings.append({"check": "FACT-fundamental", "severity": "MINOR",
                                 "message": (f"{sym} {name.upper()} mới nhất (DNSE) ≈ {real:,.2f}, "
                                             f"bài nêu {val:,.2f} — ghi rõ kỳ số liệu hoặc cập nhật"),
                                 "excerpt": sent.strip()[:110]})

    # 4. Staleness - a dated figure older than STALE_MONTHS needs a current counterpart
    now = datetime.now(timezone.utc)
    newest = None
    olds = []
    for m in TEMPORAL.finditer(text):
        mo = int(m.group(1) or ((int(m.group(3)) - 1) * 3 + 1))
        yr = int(m.group(2) or m.group(4))
        when = datetime(yr, max(1, min(12, mo)), 1, tzinfo=timezone.utc)
        newest = when if newest is None or when > newest else newest
        if (now - when) > timedelta(days=30 * STALE_MONTHS):
            olds.append(f"{mo}/{yr}")
    if olds and (newest is None or (now - newest) > timedelta(days=30 * STALE_MONTHS)):
        findings.append({"check": "FACT-stale", "severity": "MAJOR",
                         "message": (f"Mọi mốc số liệu đều cũ hơn {STALE_MONTHS} tháng ({', '.join(sorted(set(olds))[:4])}) "
                                     f"— bổ sung 1 mốc hiện tại để bài không bị đọc là lỗi thời")})

    if as_json:
        print(json.dumps({"file": str(path), "findings": findings, "soft_errors": soft},
                         ensure_ascii=False, indent=2))
    else:
        print(f"\nFACT CHECK — {path.name}")
        print(f"{len(claims)} mốc chỉ số có ngày · {len(findings)} vấn đề")
        print("-" * 78)
        for f in findings:
            print(f"[{f['severity']:<8}] {f['check']:<18} {f['message']}")
            if f.get("excerpt"):
                print(f"{'':12}“{f['excerpt']}”")
        if not findings:
            print("Không phát hiện số liệu sai hoặc lỗi thời.")
        for s in soft:
            print(f"[soft]     {s}")
    return 1 if any(f["severity"] in ("CRITICAL", "MAJOR") for f in findings) else 0


# --------------------------- brief ---------------------------
def brief(tickers: list[str], days: int, refresh: bool) -> int:
    cache = load_cache()
    print(f"# Data pack — {datetime.now().strftime('%d/%m/%Y')}")
    print("Mọi số liệu dưới đây PHẢI đi kèm mốc thời gian khi đưa vào bài.\n")
    print("## Cấu trúc thị trường (không hết hạn)")
    for s in STRUCTURAL:
        print(f"- {s}")
    print("\n## Dữ liệu phiên gần nhất")
    down = []
    for sym in tickers:
        try:
            print("- " + fmt_summary(summarise(sym, history(sym, days, cache, refresh))))
        except SourceDown as e:
            down.append(f"{sym}: {e}")
    for x in down:
        print(f"- [không lấy được] {x}")
    if "VNINDEX" in (t.upper() for t in tickers):
        print("\n## Định giá & tâm lý thị trường (DNSE MCP - trích HOSE/nguồn gốc khi đưa vào bài)")
        for line in fmt_market(cache):
            print(line)
    stocks = [t.upper() for t in tickers if t.upper() not in INDEXES]
    if stocks:
        print("\n## Chỉ số tài chính (DNSE MCP - chỉ để lấy/kiểm số, trong bài trích BCTC/HOSE)")
        for sym in stocks:
            for line in fmt_fundamentals(sym, cache):
                print(line)
    if down and len(down) == len(tickers):
        print("\nNguồn dữ liệu không truy cập được — viết bài bằng dữ kiện cấu trúc, đừng chặn pipeline.")
        return 3
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--brief", action="store_true")
    ap.add_argument("--tickers", default="VNINDEX,VN30")
    ap.add_argument("--ticker")
    ap.add_argument("--index")
    ap.add_argument("--years", help="vd 2022,2026 — in đỉnh/đáy từng năm")
    ap.add_argument("--days", type=int, default=60)
    ap.add_argument("--verify")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--ingest", help="file JSON response DNSE MCP, '-' = stdin")
    ap.add_argument("--symbol", help="mã CK của response --ingest")
    ap.add_argument("--code", help="code financial_get_business_result (mặc định BUSINESS_RESULT)")
    ap.add_argument("--rsi", action="store_true", help="với --ticker/--index: RSI(14) + các lần vào vùng 30/70")
    a = ap.parse_args()

    if a.ingest:
        if not a.symbol:
            print("--ingest cần --symbol", file=sys.stderr)
            return 2
        text = sys.stdin.read() if a.ingest == "-" else read_text(Path(a.ingest))[0]
        try:
            print("Đã lưu " + ingest(text, a.symbol, a.code))
        except ValueError as e:
            print(f"Lỗi ingest: {e}", file=sys.stderr)
            return 2
        return 0

    try:
        if a.verify:
            p = Path(a.verify)
            if not p.exists():
                print(f"Không tìm thấy {p}", file=sys.stderr)
                return 2
            return verify_file(p, a.json)
        if a.ticker or a.index:
            sym = (a.ticker or a.index).upper()
            if a.rsi:
                print("\n".join(rsi_report(sym, a.days)))
                return 0
            if a.years:
                y0, y1 = (int(x) for x in a.years.split(","))
                for y in range(y0, y1 + 1):
                    try:
                        raw = history_range(sym, y, y + 1)
                    except SourceDown as e:
                        print(f"{y}: {e}")
                        continue
                    # Report BOTH measures: an index peak quoted from closing prices differs
                    # from the intraday peak (2022: 1.529 vs 1.536). Articles should cite the
                    # closing figure and say so; mixing the two silently is a factual slip.
                    c, t, h, l = raw["c"], raw["t"], raw["h"], raw["l"]
                    chi = max(range(len(c)), key=lambda i: c[i])
                    clo = min(range(len(c)), key=lambda i: c[i])
                    print(f"{y}: {len(t):3} phiên")
                    print(f"      đóng cửa : đỉnh {c[chi]:>9,.0f} ({d(t[chi])}) · đáy {c[clo]:>9,.0f} ({d(t[clo])}) · cuối kỳ {c[-1]:,.0f}")
                    print(f"      intraday : đỉnh {max(h):>9,.0f} · đáy {min(l):>9,.0f}")
                return 0
            s = summarise(sym, history(sym, a.days, refresh=a.refresh))
            print(json.dumps(s, ensure_ascii=False, indent=2) if a.json else fmt_summary(s))
            return 0
        if a.refresh and not a.brief:
            # Keep DNSE fundamentals: they come from a manual MCP call, not a refetchable URL.
            c = load_cache()
            save_cache({"hist": {}, "symbols": {}, "fund": c.get("fund", {})})
            print("Đã xóa cache giá + danh sách mã (giữ chỉ số tài chính DNSE)")
            return 0
        return brief([x.strip() for x in a.tickers.split(",") if x.strip()], a.days, a.refresh)
    except SourceDown as e:
        print(f"Nguồn dữ liệu không truy cập được: {e}", file=sys.stderr)
        print("Pipeline KHÔNG bị chặn — viết bài bằng dữ kiện cấu trúc thị trường.", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
