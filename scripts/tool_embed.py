#!/usr/bin/env python3
"""Build a self-contained HTML snippet for each tool in an outline's `Tool_Plan`, ready to embed in the CMS.

Usage:
    python scripts/tool_embed.py <slug | path/to/outline.md>        # write knowledge/3-seo/content/4-cms/tools/<slug>-<id>.html
    python scripts/tool_embed.py <slug> --stdout

The snippet is plain HTML: one <div> with inline styles (no <style>, no external file, no library) and one small
inline <script>. Results for the `default` inputs are pre-rendered, and inputs stay read-only until the script runs,
so a CMS that strips <script> still shows a correct worked example instead of a broken calculator.
md_to_cms_html.py replaces a `<!-- TOOL: <id> … -->` line in the article with this snippet.
"""
from __future__ import annotations

import argparse
import ast
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import PROOT, OUTLINES_DIR, relp  # noqa: E402  (active project root)
from outline_lint import tool_eval  # noqa: E402  (same whitelist as the lint and the Studio preview)

TOOLS_DIR = PROOT / "knowledge/3-seo/content/4-cms/tools"
JS_FUNCS = {"min": "Math.min", "max": "Math.max", "abs": "Math.abs", "round": "R"}


def to_js(formula: str, keys: set[str]) -> str:
    """Translate a whitelisted arithmetic formula to a JS expression over `v.<key>`."""
    ops = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/"}

    def js(n):
        if isinstance(n, ast.Expression): return js(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool): return repr(n.value)
        if isinstance(n, ast.Name) and n.id in keys: return f"v.{n.id}"
        if isinstance(n, ast.BinOp) and type(n.op) in ops: return f"({js(n.left)}{ops[type(n.op)]}{js(n.right)})"
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)): return f"({'-' if isinstance(n.op, ast.USub) else '+'}{js(n.operand)})"
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in JS_FUNCS and not n.keywords:
            return f"{JS_FUNCS[n.func.id]}({','.join(js(a) for a in n.args)})"
        raise ValueError(f"công thức không hợp lệ: {formula}")
    return js(ast.parse(str(formula), mode="eval"))


def fmt(x: float) -> str:
    """vi-VN number: 4.000.000 · 2,5 (max 2 decimals)."""
    if x != x or x in (float("inf"), float("-inf")):
        return "—"
    neg, x = x < 0, round(abs(x), 2)
    whole, frac = int(x), round(x - int(x), 2)
    s = f"{whole:,}".replace(",", ".")
    if frac:
        s += "," + f"{frac:.2f}"[2:].rstrip("0")
    return ("-" if neg else "") + s


def colors() -> dict:
    try:
        c = json.loads((PROOT / "knowledge/1-brand/brand.json").read_text(encoding="utf-8")).get("colors", {})
    except (OSError, ValueError):
        c = {}
    d = c.get("derived", {})
    return {"ink": c.get("gunmetal", "#272D2B"), "accent": c.get("pine_teal", "#1D4130"), "line": d.get("line", "#DCE5E0"),
            "bg": d.get("mint_50", "#F2FBF6"), "sub": d.get("ink_3", "#666F6C"), "white": c.get("white", "#FFFFFF")}


def snippet(slug: str, t: dict) -> str:
    tid = str(t.get("id") or "TOOL1")
    uid = re.sub(r"[^a-z0-9-]", "-", f"tool-{slug}-{tid}".lower())
    inputs = [x for x in t.get("inputs") or [] if isinstance(x, dict)]
    outputs = [x for x in t.get("outputs") or [] if isinstance(x, dict)]
    values = {str(x["key"]): float(x.get("default") or 0) for x in inputs}
    keys = set(values)
    c = colors()
    e = lambda v: html.escape(str(v or ""), quote=True)
    box = f"border:1px solid {c['line']};border-radius:12px;background:{c['bg']};padding:20px;margin:24px 0;color:{c['ink']};font-family:inherit"
    field = f"width:100%;box-sizing:border-box;padding:10px 12px;border:1px solid {c['line']};border-radius:8px;background:{c['white']};font:inherit;font-size:16px;color:{c['ink']}"
    rows = []
    for x in inputs:
        rows.append(f'<label style="display:block;margin:0 0 12px"><span style="display:block;font-size:14px;color:{c["sub"]};margin-bottom:4px">'
                    f'{e(x.get("label") or x["key"])}{" (" + e(x.get("unit")) + ")" if x.get("unit") else ""}</span>'
                    f'<input type="number" inputmode="decimal" step="any" data-k="{e(x["key"])}" value="{e(x.get("default"))}" readonly style="{field}"></label>')
    outs = []
    for i, o in enumerate(outputs):
        val = fmt(tool_eval(o.get("formula", ""), values))
        outs.append(f'<p style="margin:0 0 10px;padding:12px 14px;background:{c["white"]};border:1px solid {c["line"]};border-radius:8px">'
                    f'<span style="display:block;font-size:14px;color:{c["sub"]}">{e(o.get("label"))}</span>'
                    f'<strong data-o="{i}" style="font-size:24px;color:{c["accent"]}">{val}</strong> {e(o.get("unit"))}</p>')
    funcs = ",".join(f"function(v){{return {to_js(o.get('formula', ''), keys)};}}" for o in outputs)
    script = ("(function(){var b=document.getElementById('" + uid + "');if(!b)return;"
              "var R=function(x,d){d=d||0;var m=Math.pow(10,d);return Math.round(x*m)/m;};"
              "var F=[" + funcs + "];"
              "var nf=new Intl.NumberFormat('vi-VN',{maximumFractionDigits:2});"
              "var ins=b.querySelectorAll('input[data-k]');"
              "function run(){var v={};for(var i=0;i<ins.length;i++){v[ins[i].getAttribute('data-k')]=parseFloat(ins[i].value)||0;}"
              "for(var j=0;j<F.length;j++){var r=F[j](v),el=b.querySelector('[data-o=\"'+j+'\"]');if(el)el.textContent=isFinite(r)?nf.format(r):'—';}}"
              "for(var k=0;k<ins.length;k++){ins[k].removeAttribute('readonly');ins[k].addEventListener('input',run);}"
              "var n=b.querySelector('[data-static-note]');if(n)n.parentNode.removeChild(n);})();")
    note = f'<p style="margin:12px 0 0;font-size:13px;color:{c["sub"]}"><em>{e(t.get("note"))}</em></p>' if t.get("note") else ""
    return (f'<div class="dsc-tool" id="{uid}" style="{box}">\n'
            f'<p style="margin:0 0 4px;font-weight:700;font-size:18px">{e(t.get("name"))}</p>\n'
            + (f'<p style="margin:0 0 16px;font-size:14px;color:{c["sub"]}">{e(t.get("purpose"))}</p>\n' if t.get("purpose") else "")
            + "\n".join(rows) + "\n" + "\n".join(outs) + "\n"
            + f'<p data-static-note style="margin:8px 0 0;font-size:13px;color:{c["sub"]}">Ví dụ với số mặc định.</p>\n'
            + note + ("\n" if note else "")
            + f"<script>{script}</script>\n</div>")


def find_outline(arg: str) -> Path:
    p = Path(arg)
    if p.suffix == ".md" and p.exists():
        return p
    for cand in (OUTLINES_DIR / f"{arg}.md", OUTLINES_DIR / f"Outline-{arg}.md"):
        if cand.exists():
            return cand
    archived = sorted((PROOT / "knowledge/3-seo/content/archive" / arg).glob("*.md")) if (PROOT / "knowledge/3-seo/content/archive" / arg).is_dir() else []
    for f in archived:
        if "Tool_Plan:" in f.read_text(encoding="utf-8"):
            return f
    sys.exit(f"Không tìm thấy outline có Tool_Plan cho: {arg}")


def load_tools(path: Path) -> tuple[str, list[dict]]:
    import yaml
    text = path.read_text(encoding="utf-8")
    m = re.match(r"\A﻿?---\n(.*?)\n---\n", text, re.S)
    fm = yaml.safe_load(m.group(1)) if m else {}
    slug = re.sub(r"^(Outline|Draft|Final|Optimize)-", "", path.stem)
    return slug, [t for t in (fm or {}).get("Tool_Plan") or [] if isinstance(t, dict)]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("article", help="slug hoặc đường dẫn outline .md")
    ap.add_argument("--stdout", action="store_true")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    slug, tools = load_tools(find_outline(a.article))
    if not tools:
        print("Outline không có Tool_Plan — không có gì để dựng.")
        return 0
    for t in tools:
        try:
            out = snippet(slug, t)
        except (ValueError, SyntaxError, KeyError, TypeError, ZeroDivisionError) as e:
            print(f"Lỗi tool {t.get('id')}: {e}", file=sys.stderr)
            return 1
        if a.stdout:
            print(out)
            continue
        TOOLS_DIR.mkdir(parents=True, exist_ok=True)
        f = TOOLS_DIR / f"{slug}-{t.get('id')}.html"
        f.write_text(out + "\n", encoding="utf-8")
        print(f"{t.get('id')}: {relp(f)} ({len(out):,} ký tự) — trong bài đặt dòng `<!-- TOOL: {t.get('id')} -->` tại H2 “{t.get('h2')}”")
    return 0


if __name__ == "__main__":
    sys.exit(main())
