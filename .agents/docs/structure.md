# Cấu trúc workspace

> Tách từ AGENTS.md §8.

```text
.agents/     ENGINE dùng chung, trung lập ngành
  context.md (hướng dẫn) · skills/<tên>/ · rules/ (seo-formatting) · memory/instincts-core.md · config/ (gitignored)
  core/ (protocol, creative layouts) · domains/ (social, ads, campaign, video)
  packs/<ngành>/   rule + dữ liệu theo ngành (finance-vn: compliance, fact cấu trúc, term background)
  templates/project/   khung project mới (scripts/project.py new)
projects/<slug>/     1 thư mục / project (brand, khách hàng)
  project.json · context.md · rules/ · memory/ (instincts, DECISIONS) · cache/ (sitemap, market, news) · scripts/ (script riêng)
  knowledge/   ↓ (root `knowledge` = link tới projects/<active>/knowledge; mục đích từng thư mục: knowledge/README.md)
knowledge/   = projects/<p>/knowledge/
  0-dashboard/ bảng điều hành, sinh tự động — không sửa tay
  1-brand/     brand + cách viết cho mọi kênh: profile, personas, brand-facts.json, brand.json, DESIGN.md, anti-ai-rules, glossary, source-whitelist
  2-market/    market-landscape · research/ · competitors/ (competitors.json, watch/<tuần>.md, profiles/)
  3-seo/       TOÀN BỘ kênh SEO
    strategy/    pages.csv (registry: 1 dòng/URL) · taxonomy.json (pillar/hub/spoke) · opportunities · topical-map
    content/     1-outlines → 2-drafts → 3-finalized → 4-cms · archive/ · images/ · audits/<đợt>/
    links/       plans/ (đợt sửa link) · dashboard.md, link-graph.html (audit) · archive/
    logs/        revision-log, qa-*-log, publish-ledger (script ghi, không sửa tay)
  4-channels/  ads/ · email/ · landing/ · social/ (syndication) · video/ (job VID-*, phiên bản + 2 gate)
  5-analytics/ KPI, báo cáo
  6-campaigns/ job đa kênh CMP-YYMMDD-slug/ (scripts/campaign.py)
  raw/         dữ liệu thô, live/ snapshot site, serp/ cache
portfolio/   trang tổng mọi project (scripts/build_portfolio.py, sinh tự động)
scripts/     script Python dùng chung (_common.py resolve project active) · hooks/ (Claude Code) · tests/ unittest (`python -m unittest discover -s tests`)
```

---
