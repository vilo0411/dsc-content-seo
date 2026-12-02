# DSC creative demo

Start the next session with [FEEDBACK_NEXT_SESSION.md](FEEDBACK_NEXT_SESSION.md). It records user feedback, approved choices, rejected directions and pending review. [DSC_DEMO_HANDOFF.md](DSC_DEMO_HANDOFF.md) contains technical history.

The current local review page is `review-final-v03.html`. Rendered MP4s, original stock videos, voice auditions and `_preview/` are intentionally excluded from Git; they remain on the working machine. A fresh clone must rebuild them. The two approved narration folders retain the final WAVs and timing manifests; rejected takes are excluded. The recorded SFX used in V03 and their Mixkit index are included in `src/audio/sfx_real/`.

## Rebuild V03 from the repository root

Requirements: Python with `numpy`, `requests`, `google-auth`, `playwright`; FFmpeg/FFprobe on PATH; a Playwright-compatible Chromium/Edge browser. Existing final narration is cached; creating new narration additionally requires an authorized Google Cloud TTS service account in local `.env` as `GCP_SA_KEY`. Never commit credentials.

1. Restore the Mixkit clips listed in `assets/broll/credits.json` into `demo/assets/broll/`, preserving filenames and license records. These are required only for B-roll.
2. `python demo/src/music_v03.py` generates the 122 BPM bed.
3. `python demo/src/prepare_v03.py`
4. `python demo/src/finish_v03.py prepare`
5. `python demo/src/build_broll.py demo/src/broll_finalv3.json demo/_preview/broll_v03_base.mp4`
6. `python demo/src/render_v03.py a06`, then `a04`, then `broll`.
7. `python demo/src/finish_v03.py a06`, then `a04`, then `broll`.

Create `demo/_preview/` before rendering on a fresh clone. Poster and frame-review images can be regenerated with FFmpeg or `render.py frame`; their absence does not prevent playback of rebuilt MP4s. Rebuild voice auditions only if needed; `music_v03.py` skips missing audition files.

Sources and assets are under `src/` and `assets/`; fonts and license records are included. Original brief: `../DSC_Creative_Demo_Brief.md`. The competitor reference-media folder mentioned in the brief is local reference material and is not part of this code snapshot.
