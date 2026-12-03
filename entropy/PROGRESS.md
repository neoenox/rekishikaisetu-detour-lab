# Entropy governance — progress

Goal: make the canonical implementation findable and enforced by machine, so a
concept change touches one place. Working branch: `entropy-governance`.

## Status

- [x] Phase 1 — current-state analysis (no code changes)
- [x] Phase 2 — batches effectively complete. `OFFENDERS` shrank 24 → 2:
  - `shorts_pipeline.py` is the single canonical module (ADR-0001):
    narration/SRT/overlay chrome/mix/validation/background gate/render/mux.
  - `tests/test_architecture.py` ratchet: every `build_*.py` is classified;
    `OFFENDERS` baseline may only shrink. A new private copy of a pipeline
    helper fails the suite.
  - Migrated to `shorts_pipeline` (22 scripts): dew_point, storm_cloud,
    rainbow, dark_sky, fog_cloud, hot_road_mirage, rainbow_order,
    shadow_sharpness, polar_water, cloud_float, ice_floats, mirror_flip,
    soap_bubble_colors, sound_in_water, star_twinkle, moon_follow,
    lightning_thunder, ninjasat_thermosphere, violet, sunset, straw, moon,
    blood_moon, clouds, deepsea, glass, iceberg, stars.
  - Remaining `OFFENDERS` = `build_red_sprite.py`, `build_storm_cloud_v2.py`:
    both use bespoke overlay designs (per-scene colors/gradients, custom
    SRT timing, WARN-not-raise policy) that predate the canonical chrome.
    Converging them changes rendered output → recorded as pending human
    decision in TASK_POOL.md, not silently migrated.
  - `short_build.py` duplicate module and its docs/tests removed;
    `entropy/AUTHORITY.md` is the authority table (linked from README,
    AGENT_TEAM.md).
- [x] Ratchet verified: a probe `build_ratchet_probe.py` defining `font()`
  fails `test_no_new_pipeline_reimplementations`; removing it restores green.
- [~] Phase 3 — deliverables below; agent eval is a doc-trace substitute
  (subagent sessions unavailable: "no API providers").

## Before / after

| Concept | Before | After | Enforcement |
| --- | --- | --- | --- |
| Narration TTS + timing + SRT | 34 private copies across `build_*.py` | `sp.make_audio` / `sp.synth_scene` / `sp.make_srt` | AST ratchet + `test_shorts_pipeline.py` |
| Overlay chrome (panel, 2-line captions, footer) | 35 copies; drift: panel alpha 205/210/220/230, caption font 54 vs 58, stroke on/off | `sp.draw_chrome` / `sp.scene_overlay_png` (`panel="lower"` variant) | ratchet |
| `font()` / `fit_text()` / `arrow()` | 31 / ~15 identical copies | `sp.font` / `sp.fit_text` / `sp.arrow` | ratchet |
| Scene-length + duration validation, concat list | ~30 copies of asserts | `sp.check_scene_lengths` / `sp.check_duration` / `sp.write_concat_list` | ratchet + unit tests |
| Final ffmpeg mix (BGM + loudnorm + limiter) | 3 conventions: BGM 0.10 (12 scripts) vs 0.06 (22), `alimiter` in only 13, `limit=0.95` outlier in red_sprite | `sp.audio_mix_filter` + `sp.mux_final` — one spec (ADR-0002: BGM 0.06, loudnorm I=-14/TP=-1.5/LRA=11, alimiter limit=0.7) | ratchet + `test_mix_filter` |
| ffmpeg / ytkit path | `sys.path.insert(0, "E:\\yt-shorts-kit")` hardcoded per script | `sp.ffmpeg()` / `sp.ensure_ytkit()` | ratchet (names in PIPELINE_NAMES) |
| AI background generation | 13 private `generate_background` copies, wait 900 vs 1800 s, bypassed distinctness gate | `background_generator.generate_backgrounds` + `sp.check_background_gate` + `check_backgrounds.assert_distinct_backgrounds` | gate functions + SPEC §4 |
| "Which implementation" knowledge | `IMPLEMENTATION_MAP.md` + `ENTROPY_*.md` + `short_build.py` vs `shorts_pipeline.py` duplication | `entropy/AUTHORITY.md`, linked from README.md and AGENT_TEAM.md | docs |
| Pipeline tests | zero coverage | `tests/test_shorts_pipeline.py` (33 tests total in suite) | pytest |

Visible changes for migrated episodes: narration/SRT/chrome pixel-identical
(same constants); audio mix converges on ADR-0002 — scripts that rendered
BGM at 0.10 or without `alimiter` now match the channel-standard mix. That
is the intended bug fix (B1-a), not a regression.

## Bugs found (summary; details in TASK_POOL.md)

- B1-a BGM loudness drift — fixed going forward via `audio_mix_filter`;
  already-rendered videos keep their old mix (rebuilds are human-scheduled).
- B1-b `build_red_sprite.py` `alimiter=limit=0.95` vs canonical 0.7 —
  authored that way in `6e7ecc4`; converges when the script migrates.
- B1-c `build_fv.py` brittle scene-count/timing reads — frozen draft,
  record only.
- B1-d narration-timing drift converged: `cloud_float` used gap 0.10 s /
  tail 0.6 s (canonical 0.2/1.0); `ice_floats`, `mirror_flip`,
  `soap_bubble_colors` mixes lacked `alimiter` entirely — all now render
  through `sp.make_audio` / `sp.audio_mix_filter` on next rebuild.
- B1-e `star_twinkle` scene-1 opening was re-synthesized at speed 0.96 and
  padded to a fixed span (`fit_opening`); kept as an episode command on
  `sp.synth_scene` — the only sanctioned per-scene speed exception.
- Compliance flag (TASK_POOL.md): single-clip background episodes may violate
  the 2026-11-30 background rule; publication decisions are human-owned.

## Agent eval (substitute — no subagent API available)

Traced three typical requirements as a newcomer would, starting from
README.md / AGENT_TEAM.md:

1. **"Build a new Short about X"** → AGENT_TEAM.md:31 → AUTHORITY.md
   "Episode build pipeline" → copy `build_dew_point.py` structure, import
   `shorts_pipeline as sp`. PASS.
2. **"BGM too loud, change it for all videos"** → AUTHORITY.md "Final mux"
   row → `sp.audio_mix_filter`/`sp.mux_final`, spec in ADR-0002. Canonical
   location is findable in one hop. CAVEAT: only migrated scripts use it;
   the 2 remaining OFFENDERS still carry private mixes pending the
   overlay-design decision recorded in TASK_POOL.md.
3. **"Caption text too small, enlarge everywhere"** → AUTHORITY.md "Overlay
   chrome" row → `sp.draw_chrome`/`sp.scene_overlay_png`. Same coverage
   caveat as (2).

Violation check: `build_ratchet_probe.py` defining `font()` fails
`test_no_new_pipeline_reimplementations` — machine stops re-divergence.
Honest gap: a true fresh-session eval could not run (subagent API
unavailable); the trace above is self-administered.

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
