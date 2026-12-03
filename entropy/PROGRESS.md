# Entropy governance — progress

Goal: make the canonical implementation findable and enforced by machine, so a
concept change touches one place. Working branch: `entropy-governance`.

## Status

- [x] Phase 1 — current-state analysis (no code changes)
- [~] Phase 2 — batches in flight (see TASK_POOL.md). Done so far:
  - `shorts_pipeline.py` is the single canonical module (ADR-0001):
    narration/SRT/overlay chrome/mix/validation/background gate/render/mux.
  - `tests/test_architecture.py` ratchet: every `build_*.py` is classified;
    `OFFENDERS` baseline (24 scripts still defining pipeline helpers) may
    only shrink. A new private copy of a pipeline helper fails the suite.
  - Migrated to `shorts_pipeline`: dew_point, storm_cloud, rainbow,
    dark_sky, fog_cloud, hot_road_mirage (+ parallel batch work ongoing).
  - `short_build.py` duplicate module and its docs/tests removed;
    `entropy/AUTHORITY.md` is the authority table (linked from README,
    AGENT_TEAM.md).
- [x] Ratchet verified: a probe `build_ratchet_probe.py` defining `font()`
  fails `test_no_new_pipeline_reimplementations`; removing it restores green.
- [ ] Phase 3 — deliverables: before/after table, bug list, authority table,
  agent eval (AUTHORITY.md done; rest pending)

## Environment notes

- Repo: `E:\rekishikaisetu-detour-lab` (YouTube Shorts production pipeline, Python 3.12).
- `python` on PATH is the WindowsApps stub; use
  `C:\Users\neoen\AppData\Local\Programs\Python\Python312\python.exe`.
- Tests: `PYTHONPATH=E:\yt-shorts-kit python -m pytest tests/ -q` → 33 passed (2026-12-03).
- **A parallel agent session is concurrently migrating `build_*.py` scripts
  on this same branch.** Before editing any `build_*.py` or
  `tests/test_architecture.py` OFFENDERS, check `git status`/`git log` —
  their uncommitted work is in the same working tree.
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
