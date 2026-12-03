# DSC creative demo → chiến dịch CMP-261203-video-mo-tai-khoan-f0

Từ 03/12/2026 thư mục `demo/` ở gốc repo đã chuyển vào đây. Brief chiến dịch: [../../brief.md](../../brief.md). Brief creative gốc: [../DSC_Creative_Demo_Brief.md](../DSC_Creative_Demo_Brief.md). Bài học rút ra từ feedback: `.agents/domains/video/learnings.md`.

## Cấu trúc (dọn 03/12/2026)
- `ads/<G?_A??>/` — bản cuối V05 cho từng angle: ảnh 4:5 + `VID_SOUND` + `VID_MUSIC` + `VO-BROLL`. `finish_v05.py export` ghi thẳng vào đây; `review-v05.html` / `review-v05-f0.html` trỏ vào đây.
- `src/` — pipeline V05 (cần `voice_v04.py`, `finish_v04.py`, `script_v04.json` vì V05 import). `assets/`, `src/audio/` — tài nguyên dùng lại.
- `_old/` — bản cũ V01–V04, chỉ để tra: `review/` (board V01, trang duyệt v02–v04, step2/3, SCRIPTS_V03), `src/` (HTML/JSON/script V01–V04 — không chạy được tại chỗ vì đường dẫn tương đối), `ads_v04/` (MP4 A06 V04).
- `_preview/` — file render trung gian, xóa thoải mái.

**Mọi lệnh chạy từ thư mục này** (`cd projects/dsc/knowledge/6-campaigns/CMP-261203-video-mo-tai-khoan-f0/video/demo-a06-a04`). Script tự tìm gốc repo để đọc `.env` (`GCP_SA_KEY`).

## Dựng lại V04 (bản hiện hành: nhạc Happy Times · mk_158, giọng Leda)
```bash
python3 src/voice_v04.py tts Leda punchy          # 1 take/câu, nghỉ chèn tại khoảng lặng; cache *_raw.wav
python3 src/beat_fit.py a06 158 && python3 src/beat_fit.py a04 158
python3 src/finish_v04.py prepare 158
python3 src/build_broll.py src/broll_v04_mk158.json _preview/broll_v04_base.mp4   # cần clip Mixkit trong assets/broll/ (tải theo credits.json)
python3 src/render_v04.py a06 158 && python3 src/finish_v04.py a06 158             # nhạc + giọng
python3 src/render_v04.py a06 158 nocap && python3 src/finish_v04.py a06 158 novo  # chỉ nhạc, không karaoke
python3 src/render_v04.py broll 158 && python3 src/finish_v04.py broll 158         # B-roll
```
Trang duyệt từng phần: `python3 -m http.server 8765` tại đây → `review-v04.html`.

---

## Lịch sử: V03

Start the next session with [FEEDBACK_NEXT_SESSION.md](FEEDBACK_NEXT_SESSION.md). It records user feedback, approved choices, rejected directions and pending review. [DSC_DEMO_HANDOFF.md](DSC_DEMO_HANDOFF.md) contains technical history.

The current local review page is `review-final-v03.html`. Rendered MP4s, original stock videos, voice auditions and `_preview/` are intentionally excluded from Git; they remain on the working machine. A fresh clone must rebuild them. The two approved narration folders retain the final WAVs and timing manifests; rejected takes are excluded. The recorded SFX used in V03 and their Mixkit index are included in `src/audio/sfx_real/`.

## Rebuild V03 from the repository root

Requirements: Python with `numpy`, `requests`, `google-auth`, `playwright`; FFmpeg/FFprobe on PATH; a Playwright-compatible Chromium/Edge browser. Existing final narration is cached; creating new narration additionally requires an authorized Google Cloud TTS service account in local `.env` as `GCP_SA_KEY`. Never commit credentials.

1. Restore the Mixkit clips listed in `assets/broll/credits.json` into `assets/broll/`, preserving filenames and license records. These are required only for B-roll.
2. `python3 src/music_v03.py` generates the 122 BPM bed.
3. `python3 src/prepare_v03.py`
4. `python3 src/finish_v03.py prepare`
5. `python3 src/build_broll.py src/broll_finalv3.json _preview/broll_v03_base.mp4`
6. `python3 src/render_v03.py a06`, then `a04`, then `broll`.
7. `python3 src/finish_v03.py a06`, then `a04`, then `broll`.

Create `_preview/` before rendering on a fresh clone. Poster and frame-review images can be regenerated with FFmpeg or `render.py frame`; their absence does not prevent playback of rebuilt MP4s. Rebuild voice auditions only if needed; `music_v03.py` skips missing audition files.

Sources and assets are under `src/` and `assets/`; fonts and license records are included. Original brief: `../DSC_Creative_Demo_Brief.md`. The competitor reference-media folder mentioned in the brief is local reference material and is not part of this code snapshot.
