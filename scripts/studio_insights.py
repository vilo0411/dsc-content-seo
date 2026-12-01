"""Project-bound link inventory and GSC cache summaries for the local Studio."""
from __future__ import annotations

from collections import Counter, defaultdict
import csv
from datetime import datetime
from urllib.parse import urlsplit, urljoin, unquote

import studio_data as sd


def csv_rows(file):
    if not file.is_file(): return []
    with file.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def age(value):
    try:
        date = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return max(0, (datetime.now().astimezone() - date.astimezone()).total_seconds() / 86400)
    except (ValueError, TypeError, AttributeError): return None


def sources(proot):
    cfg = sd.load(proot / "project.json", {})
    cached = sd.load(proot / "knowledge/raw/gsc/dashboard/pages.json", {})
    meta = cached.get("meta", {})
    expected = cfg.get("gsc_property", "")
    matches = bool(expected and meta.get("property_url") == expected)
    days = age(cached.get("_cached_at"))
    period_age = age(meta.get("end_date"))
    stale = days is None or days > 7 or period_age is None or period_age > 7
    state = "unconfigured" if not expected else "missing" if not cached else "mismatch" if not matches else "stale" if stale else "cached"
    rows = cached.get("rows", []) if matches else []
    totals = meta.get("totals", {}) if matches else {}
    live_meta = sd.load(proot / "knowledge/raw/live/_meta.json", {})
    return dict(project=proot.name, host=cfg.get("host", ""), property=expected,
                gsc=dict(state=state, cached_at=cached.get("_cached_at") if matches else None,
                         start_date=meta.get("start_date") if matches else None, end_date=meta.get("end_date") if matches else None,
                         compare_start=meta.get("compare_start") if matches else None, compare_end=meta.get("compare_end") if matches else None,
                         totals=totals, returned_rows=len(rows), total_rows=meta.get("total_rows") if matches else None,
                         truncated=meta.get("truncated", False) if matches else False, rows=rows,
                         direct_connection=False, transport="agent-cache"),
                crawl=dict(exists=(proot / "knowledge/raw/live/pages.csv").is_file(),
                           has_links=(proot / "knowledge/raw/live/links.csv").is_file(),
                           updated=live_meta.get("last_run"), mode=live_meta.get("mode"),
                           stale=age(live_meta.get("last_run")) is None or age(live_meta.get("last_run")) > 7))


def links(proot, registry_rows, source=None):
    cfg = sd.load(proot / "project.json", {})
    source = source or sources(proot)
    base = cfg.get("host", "").rstrip("/") + "/"
    prefix = "/" + cfg.get("content_path", "/").strip("/") + "/"
    if prefix == "//": prefix = "/"
    host = urlsplit(base).hostname
    live = proot / "knowledge/raw/live"
    pages = csv_rows(live / "pages.csv")
    by_slug = {p["slug"]: p for p in pages}
    registry = {r["slug"]: r for r in registry_rows}
    gsc = {r.get("page", "").rstrip("/"): r for r in source["gsc"]["rows"]}
    taxonomy = sd.load(proot / "knowledge/3-seo/strategy/taxonomy.json", {})
    parents = {}
    for c in taxonomy.get("clusters", []):
        pillar = c.get("pillar")
        for g in c.get("groups", []):
            hub = g.get("hub")
            if hub: parents[hub] = [("pillar", pillar)] if pillar and pillar != hub else []
            for slug in g.get("spokes", []):
                want = [("hub", hub)] if hub and hub != slug else []
                if pillar and pillar != slug and not g.get("pillar_exempt") and not (c.get("pillar_hubs_only") and hub):
                    want.append(("pillar", pillar))
                parents[slug] = want
    inbound, outbound, targets = Counter(), Counter(), defaultdict(set)
    edges, unresolved = [], []
    has_links = source["crawl"]["has_links"]
    for row in csv_rows(live / "links.csv"):
        if row.get("kind") not in ("contextual", "xem-them") or row.get("from") not in by_slug: continue
        parsed = urlsplit(urljoin(base, row.get("to", "")))
        if parsed.hostname != host or not parsed.path.startswith(prefix): continue
        slug = unquote(parsed.path[len(prefix):].strip("/"))
        if not slug or "/" in slug: continue
        edge = dict(source=row["from"], target=slug, anchor=row.get("anchor", ""), section=row.get("section", ""), kind=row["kind"])
        if slug not in by_slug:
            unresolved.append(edge); continue
        if slug == row["from"]: continue
        edges.append(edge)
        if row["kind"] == "contextual":
            inbound[slug] += 1; outbound[row["from"]] += 1; targets[row["from"]].add(slug)
    nodes = []
    for slug, p in by_slug.items():
        reg = registry.get(slug, {})
        url = base.rstrip("/") + prefix + slug
        perf = gsc.get(url.rstrip("/"), {})
        required = parents.get(slug)
        if required is None: required = [("hub", reg["hub"])] if reg.get("hub") and reg["hub"] != slug else []
        missing = [dict(role=role, slug=target) for role, target in required if target not in targets[slug]] if has_links else []
        nodes.append(dict(slug=slug, title=p.get("title") or reg.get("title") or slug, url=url,
                          role=reg.get("role", ""), cluster=reg.get("subgroup_name") or reg.get("cluster_name", ""),
                          inbound=inbound[slug] if has_links else None, outbound=outbound[slug] if has_links else None,
                          missing=missing, clicks=perf.get("clicks"), impressions=perf.get("impressions"),
                          ctr=perf.get("ctr"), position=perf.get("position")))
    nodes.sort(key=lambda n: (not(n["missing"] or n["inbound"] == 0), -(n["clicks"] or 0), n["slug"]))
    artifacts = []
    for path, label in (("knowledge/3-seo/links/link-graph.html", "Sơ đồ liên kết"),
                         ("knowledge/3-seo/links/dashboard.md", "Báo cáo audit"),
                         ("knowledge/3-seo/strategy/topical-map.html", "Topical map")):
        if sd.file_path(proot, path, exists=False).is_file(): artifacts.append(dict(path=path, label=label))
    plans = []
    for file in sd.walk(proot / "knowledge/3-seo/links/plans"):
        if file.suffix == ".html":
            plans.append(dict(path=sd.rel(proot, file), name=file.stem, updated=datetime.fromtimestamp(file.stat().st_mtime).astimezone().isoformat(),
                              spec=sd.rel(proot, file.with_suffix(".json")) if file.with_suffix(".json").is_file() else ""))
    return dict(nodes=nodes, edges=edges, unresolved=unresolved[:100], artifacts=artifacts,
                plans=sorted(plans, key=lambda x:x["updated"], reverse=True),
                stats=dict(pages=len(nodes), contextual=sum(e["kind"] == "contextual" for e in edges) if has_links else None,
                           orphan=sum(n["inbound"] == 0 for n in nodes) if has_links else None,
                           missing_parent=sum(bool(n["missing"]) for n in nodes) if has_links else None,
                           gsc_matched=sum(n["clicks"] is not None for n in nodes)))
