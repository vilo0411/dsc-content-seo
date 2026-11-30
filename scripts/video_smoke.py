#!/usr/bin/env python3
"""Opt-in engine integration test. Produces a technical demo in scratch, never records approval.

    python3 scripts/video_smoke.py --live-tts
"""
import argparse
import json
from pathlib import Path
import shutil

import video
from video_scene import starter
from video_tts import synthesize


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--live-tts", action="store_true", required=True, help="gửi lời đọc mẫu tới Edge TTS")
    ap.add_argument("--tts-provider", choices=("edge", "gtts"), default="edge")
    a = ap.parse_args()
    dest = video.ROOT / "scratch/video-smoke" / str(video.PROJECT)
    dest.mkdir(parents=True, exist_ok=True)
    # Only structural, evergreen information; no offers, prices or investment claims.
    brand = video.CFG.get("brand", "")
    script = {"title": "Kiểm tra trước khi đặt lệnh", "cta_url": video.CFG["host"].rstrip("/") + video.CFG["primary_cta_path"],
              "scenes": [
                  {"heading": "Trước khi đặt lệnh", "text": "Dành thời gian kiểm tra thông tin", "narration": "Trước khi đặt lệnh, hãy kiểm tra.", "duration": 8},
                  {"heading": "Kiểm tra thông tin", "text": "Mã chứng khoán · Giá · Khối lượng", "narration": "Đọc lại giá và khối lượng.", "duration": 8},
                  {"heading": "Cân nhắc rủi ro", "text": "Chọn mức vốn phù hợp với kế hoạch", "narration": "Chọn mức vốn phù hợp.", "duration": 8},
                  {"heading": f"Tìm hiểu cùng {brand}", "text": "Xem thông tin trên website", "narration": f"Tìm hiểu cùng {brand}.", "duration": 6}
              ]}
    prepared = {"duration": 30, "segments": [], "engine": video.read_json(video.ENGINE_SPEC)}
    brandkit = video.brand_assets(dest)
    t = 0
    for i, scene in enumerate(script["scenes"]):
        result = synthesize(scene["narration"], video.PROOT / "cache/video/tts", provider=a.tts_provider)
        if result["duration"] > scene["duration"] - .3:
            raise ValueError("TTS dài hơn cảnh mẫu")
        file = dest / f"scene/assets/voice-{i}.mp3"
        shutil.copyfile(result["file"], file)
        prepared["segments"].append({**result, "file": str(file.relative_to(dest)), "t": t, "end": t + result["duration"]})
        t += scene["duration"]
    video.write_json(dest / "script.json", script)
    prepared["script_hash"] = video.digest(dest / "script.json")
    video.write_json(dest / "prepared.json", prepared)
    (dest / "scene/index.html").write_text(starter(script, prepared, brandkit, "explainer"), encoding="utf-8")
    video.bridge("render", dest)
    report = video.bridge("inspect", dest)
    video.write_json(dest / "smoke-result.json", {"passed": not report["issues"], "issues": report["issues"],
        "technical_demo": True, "approved": False, "loudness": report["loudness"], "file": str(dest / "out.mp4")})
    print(json.dumps(video.read_json(dest / "smoke-result.json"), ensure_ascii=False, indent=2))
    return int(bool(report["issues"]))


if __name__ == "__main__":
    raise SystemExit(main())
