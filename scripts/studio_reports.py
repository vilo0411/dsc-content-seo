#!/usr/bin/env python3
"""Import raw SEO Dashboard reports for Studio without losing report metadata.

    MKT_PROJECT=project python3 scripts/studio_reports.py save decay --file scratch/result.json
    python3 scripts/studio_reports.py status
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

import studio_data as sd
from studio_strategy import REPORTS, reports


def save(proot,kind,payload):
    if kind not in REPORTS:raise sd.StudioError("Loại báo cáo không hỗ trợ")
    if isinstance(payload,dict) and "content" in payload:payload=payload["content"]
    if isinstance(payload,list) and payload and isinstance(payload[0],dict) and "text" in payload[0]:payload=json.loads(payload[0]["text"])
    cfg=sd.load(proot/"project.json",{})
    if not isinstance(payload,dict) or not cfg.get("gsc_property") or payload.get("meta",{}).get("property_url")!=cfg["gsc_property"]:
        raise sd.StudioError("Property báo cáo không khớp project; không ghi dữ liệu")
    target=(proot/f"knowledge/raw/gsc/studio-reports/{kind}.json").resolve()
    if not target.is_relative_to(proot.resolve()):raise sd.StudioError("Ngoài project")
    sd.save(target,dict(kind=kind,property_url=cfg["gsc_property"],fetched_at=sd.now(),payload=payload))
    return target


def main():
    from _common import PROOT
    from activity_log import emit
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="cmd",required=True)
    cmd=sub.add_parser("save");cmd.add_argument("kind",choices=REPORTS);cmd.add_argument("--file")
    sub.add_parser("status")
    args=parser.parse_args()
    if args.cmd=="save":
        payload=json.loads(Path(args.file).read_text(encoding="utf-8-sig") if args.file else sys.stdin.read())
        target=save(PROOT,args.kind,payload)
        emit("analytics","sync",args.kind,skill="studio_reports",path=target)
        print(f"Đã lưu {args.kind} đúng property của {PROOT.name}")
    else:
        for row in reports(PROOT):print(f"{row['kind']}: {row['fetched_at']} · {'cũ' if row['stale'] else 'còn mới'}")


if __name__=="__main__":main()
