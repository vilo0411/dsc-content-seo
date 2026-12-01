#!/usr/bin/env python3
"""Sync the active project's article sitemap to its cache (projects/<slug>/cache/sitemap-cache.json).

Usage:
  python sync_sitemap.py [--update-index]
"""

import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts"))
from _common import CFG, KB_URL, SITEMAP_CACHE  # noqa: E402

SITEMAP_URL = CFG.get("sitemap_url", "")
CACHE_FILE = str(SITEMAP_CACHE)


def _read(src: str) -> str:
    if src.startswith("http"):
        req = urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req) as resp:
            return resp.read().decode("utf-8")
    return Path(src).read_text(encoding="utf-8")


def fetch_sitemap() -> list[str]:
    """Article URLs (under KB_URL) from the project's sitemap. Sources, first that exists:
    1. project.json site.sitemap_files — sitemap XML built in the site repo (globs, relative to site.repo; no network)
    2. project.json sitemap_url — live sitemap or sitemap index (child sitemaps are followed)."""
    site = CFG.get("site") or {}
    repo = Path(os.path.expanduser(site.get("repo", ""))) if site.get("repo") else None
    local = sorted({str(f) for pat in site.get("sitemap_files", []) for f in (repo.glob(pat) if repo else [])})
    queue = local or ([SITEMAP_URL] if SITEMAP_URL else [])
    if not queue:
        sys.exit("Thiếu `sitemap_url` (hoặc site.sitemap_files) trong project.json")
    urls, seen = [], set()
    while queue:
        src = queue.pop(0)
        if src in seen:
            continue
        seen.add(src)
        print(f"Fetching sitemap from {src}...")
        content = _read(src)
        if "<sitemapindex" in content:
            queue += re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", content)
            continue
        urls += re.findall(r"<loc>\s*(" + re.escape(KB_URL) + r"[^<\s]+)\s*</loc>", content)
    urls = sorted(set(u.rstrip("/") for u in urls))
    print(f"Fetched {len(urls)} live URLs from sitemap.")
    if local:
        newest = max(f.stat().st_mtime for d in site.get("collections", {}).values() for f in (repo / d).glob("*.json"))
        if newest > min(Path(f).stat().st_mtime for f in local):
            print("⚠️ Content của site mới hơn sitemap đã build — chạy `npm run build` ở repo site để sitemap đủ bài mới.")
    return urls


def save_cache(urls: list[str]) -> None:
    cache_data = {}
    for url in urls:
        slug = url.replace(KB_URL, "")
        cache_data[slug] = url
        # also map keywords/words inside slug
        key_words = slug.split("-")
        cache_data[" ".join(key_words)] = url
    
    os.makedirs(os.path.dirname(CACHE_FILE), exist_ok=True)
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump({"urls": urls, "mapping": cache_data}, f, ensure_ascii=False, indent=2)
    print(f"Saved sitemap cache to {CACHE_FILE}")


def search_url(term: str) -> list[str]:
    if not os.path.exists(CACHE_FILE):
        urls = fetch_sitemap()
        save_cache(urls)
    
    with open(CACHE_FILE, encoding="utf-8") as f:
        data = json.load(f)
    
    matches = []
    clean_term = term.lower().strip()
    for url in data["urls"]:
        if clean_term in url.lower():
            matches.append(url)
    return matches


if __name__ == "__main__":
    urls = fetch_sitemap()
    save_cache(urls)
