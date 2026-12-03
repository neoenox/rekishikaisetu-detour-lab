# Entropy governance — progress log

Branch: `entropy/governance`. Started 2026-12-03.

## Baseline (2026-12-03, no code changed)

- Business: English YouTube Shorts channel "The Detour Lab". ~30 finished episode build scripts, 28 canonical uploads scheduled/public.
- Stack: Python 3.12, Pillow, kokoro_onnx, soundfile, ffmpeg (via `detour_ffmpeg.py` → `ytkit.ffmpeg_tools`), FreeVideo/MiniMax H3 for AI backgrounds (via `ytkit.freevideo`), YouTube Data API (`upload_video.py`).
- Shared package: `E:\yt-shorts-kit\ytkit` (ffmpeg_tools, freevideo, loudness, qa, review, upload, project). This repo keeps only project-specific glue.
- Tests: `tests/test_upload_video.py`, `tests/test_select_video_for_review.py` only. No build-pipeline tests.
- Release: manual — build locally, chat review (`review_chat_*`), QC, `upload_video.py upload <slug> --schedule`. No CI.

### Hotspots (git log, last ~7 days = whole repo history depth)

- `build_dew_point.py`, `build_storm_cloud.py` — fixed 2026-12-03 (moving-clip composite).
- `build_red_sprite.py`, `build_storm_cloud_v2.py`, `check_backgrounds.py`, `background_generator.py` — 2026-12-02 (background rule tightening).
- `build_ninjasat_thermosphere.py` — 2026-12-02.
- `upload_video.py`, `select_video_for_review.py` + tests — 2026-11-28/29/30.
- Pattern: nearly all churn is in per-episode build scripts and the background-media rule. Every rule change (backgrounds, captions, loudness) lands as a copy-paste edit across ~20 scripts.

### Duplicate implementations

1. **Build pipeline boilerplate** — 35 `build_*.py`, ~11,622 lines total. Duplicated: `font`/`fit_text` (20–35 scripts), `stamp`/`make_srt` (~30), `make_audio`/Kokoro synth+WAV join (~32), overlay card drawing (~22 `draw_scene_image`/`make_overlay`), scene render + concat + final mux with `amix`/`loudnorm` (35). Three generations coexist: edge-tts/Piper drafts, Kokoro gen-A (per-topic clips + tint), gen-B (ai_<slug> backgrounds).
2. **Background acquisition** — `background_generator.generate_backgrounds` is already the standard (used by 6 scripts); older scripts hand-roll clip loops.
3. **Review entry points** — `script_review.py`, `script_review_video.py`, `review_video_local.py`, `ask_studio.py` (4 ways to "get a review").
4. **Voice drafts** — `build_short.py` (edge-tts, license unconfirmed), `build_short_piper.py`, `build_short_kokoro.py`, `build_short_kokoro_high.py` (bf_alice experiment) alongside the adopted Kokoro `af_heart` path.
5. **Storm cloud** — `build_storm_cloud.py` and `build_storm_cloud_v2.py` for the same episode.

### Convention deviations

- SPEC §4 still-image ban: `build_ninjasat_thermosphere.py` uses `bgN.png` stills as the background layer (gen-B1). See bugs.
- Fonts: SPEC/Noto Sans JP convention vs `build_red_sprite.py` using Arial (`arialbd.ttf`/`arial.ttf`).
- BGM: channel.toml `[bgm].file` points to `../assets/...` (outside project); all scripts hardcode `assets/bgm_maou/maou_bgm_piano12.mp3`.
- BGM level: `volume=0.06` (newest) vs `0.10` (older); `alimiter` only in ~13 scripts.
- Scene gap/tail silence: 0.2 s gap everywhere but tail varies 0.6/1.0/3.0 s; ninjasat uses 0.10 s gap.
- On-screen caption layout: 3 variants (canonical B2 card, storm_cloud_v2 variant, gen-A colored cards).

## Bugs found

### B1 — ninjasat_thermosphere built with still-image backgrounds (SPEC §4 violation, already public)

- What: `build_ninjasat_thermosphere.py:207-225` opens `bgN.png` (a still extracted from the generated clip) and uses it as the full background layer. SPEC §4 (tightened 2026-11-29, stills banned 2026-12-02) requires moving AI-generated video per scene.
- Who is affected: viewers of `ISrTKPQfqO0` (public since 2026-12-02 21:30 JST); channel compliance/disclosure.
- Reproduce: read `build_ninjasat_thermosphere.py` `draw_scene_image` — `Image.open(bg_path)` is composited under overlays; no `clipN.mp4` is used in `build()`.
- Fix status: **not fixed — needs human decision** (rebuild + re-upload replacement vs accept). Recorded in TASK_POOL #4. dew_point/storm_cloud_v2 already show the correct clip-composite pattern.

### B2 — channel.toml BGM path does not resolve

- What: `[bgm].file = "../assets/bgm_maou/maou_bgm_piano12.mp3"` resolves outside this repo (`E:\assets\...`), while every build script hardcodes `ROOT/"assets"/"bgm_maou"/maou_bgm_piano12.mp3`. The config value is dead/wrong.
- Impact: anyone wiring BGM from config gets a missing file; the "single source" is actually the hardcoded path in 35 scripts.
- Fix: pending — decide canonical path in batch for task #8.

## Batches

(see git log on this branch; one commit per batch)
