# Entropy governance — progress

Goal: make the canonical implementation findable and enforced by machine, so a
concept change touches one place. Working branch: `entropy-governance`.

## Status

- [x] Phase 1 — current-state analysis (no code changes)
- [ ] Phase 2 — task pool top items executed as batches (see TASK_POOL.md)
- [ ] Phase 3 — deliverables: before/after table, bug list, authority table, agent eval

## Environment notes

- Repo: `E:\rekishikaisetu-detour-lab` (YouTube Shorts production pipeline, Python 3.12).
- `python` on PATH is the WindowsApps stub; use
  `C:\Users\neoen\AppData\Local\Programs\Python\Python312\python.exe`.
- Tests: `PYTHONPATH=E:\yt-shorts-kit python -m pytest tests/ -q` → 20 passed (2026-12-03).
- Shared kit `E:\yt-shorts-kit` (`ytkit.*`: freevideo, review, ffmpeg_tools,
  loudnorm) is **outside this repo and out of scope** — treat as read-only.
  `E:\syowa\anokoro` is not a git repo and not part of this project.
- Uncommitted user changes present at start (VIDEO_DEW_POINT.md,
  VIDEO_STORM_CLOUD.md, WATCHDOG.yml, out_en/upload_ids.json, untracked
  assets/, research/, out_en/review_*). Do not stage them.

## Findings summary (details in TASK_POOL.md)

- ~35 `build_*.py` scripts each carry a private copy of the same pipeline:
  Kokoro TTS + scene timing + SRT (34 copies), Pillow overlay chrome
  (35 copies, drifting colors/sizes), `font()` helper (31 identical),
  FreeVideo generation (13 private copies + `background_generator.py`),
  final ffmpeg mix (3 different BGM/limiter conventions).
- Confirmed drift bug class: BGM volume 0.10 vs 0.06 and `alimiter` present
  in only 13 of 35 scripts → the same BGM is loudness-inconsistent across
  the channel. Newest convention (0.06 + alimiter) is canonical.
- `build_storm_cloud.py` vs `build_storm_cloud_v2.py`: two builds of the
  same episode.
- Five ocean-blue draft scripts (`build_short*.py`, `build_fv.py`) are
  documented non-adopted drafts; `ask_studio.py` is documented unsupported.
- Cross-script imports exist (`voice_pitch_scan` → `build_short_kokoro`,
  `rebuild_moon_reviewed` → `build_moon`): fragile, record only.
- Zero test coverage for the build pipeline; only upload/review-selection
  helpers are tested.
