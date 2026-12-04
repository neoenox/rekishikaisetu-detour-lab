# Task pool — ranked by hotspot × implementation count × drift ÷ risk

Score is ordinal (H/M/L per factor), not a formula output. "Impls" = number of
parallel implementations of the same concept found in the repo.

## Hotspots (last ~60 days, git log)

- `build_*.py` family: every episode adds a ~300–480-line script; the last
  commits repeatedly fix the same pipeline code in multiple files at once
  (e.g. `6e7ecc4` red sprite, `6dea1ed` dew point/storm cloud composite fix —
  the same fix had to be applied per-script).
- `out_en/*` review/upload logs churn constantly but are data, not code.
- `upload_video.py`, `select_video_for_review.py`: stable, tested, low churn.

## Duplicate implementations

| # | Concept | Implementations | Drift observed |
|---|---------|-----------------|----------------|
| D1 | Narration TTS + timing + SRT (`synth_scene`, `make_audio`, `wav_duration`, `stamp`, `make_srt`) | 34 build scripts | gap 0.2 s / tail 1.0 s consistent; slug-named outputs; minor variants |
| D2 | Overlay chrome: heading panel, 2-line keyword caption strip, "THE DETOUR LAB" footer | 35 scripts | panel alpha 205/210/220/230; caption strip y 1400–1660 consistent but font 54 vs 58, stroke on/off |
| D3 | `font()` NotoSansJP-VF helper | 31 scripts | identical |
| D4 | `fit_text()` / `arrow()` drawing helpers | ~15 new-gen scripts | near-identical copies |
| D5 | FreeVideo background generation | `background_generator.py` + 13 per-script `generate_background` | wait limit 900 vs 1800 s; per-script single-clip fallback vs pool-of-clips; record schema differs |
| D6 | Final ffmpeg mix (BGM + loudnorm + limiter) | 35 scripts, 3 conventions | BGM vol 0.10 (12, old) vs 0.06 (22, new); `alimiter` only in 13; red_sprite uses limit=0.95 vs 0.7 elsewhere; one script pads/trims differently |
| D7 | Scene length (3–9 s) + duration (30–45 s) validation + concat list | ~30 scripts | duplicated asserts, slug-named list files |
| D8 | Storm-cloud episode build | `build_storm_cloud.py` + `build_storm_cloud_v2.py` | v2 is the rebuilt/AI-bg version; v1 superseded but kept |
| D9 | Ocean-blue episode builds | `build_short.py`, `build_short_piper.py`, `build_short_kokoro.py`, `build_short_kokoro_high.py`, `build_fv.py`, `rebuild_moon_reviewed.py`-style one-offs | documented drafts; `build_fv.py` is the adopted final |
| D10 | Script/video review entry points | `script_review.py`, `script_review_video.py`, `review_video_local.py`, `ask_studio.py` | ask_studio documented unsupported; thin wrappers over ytkit.review |

## Convention deviations

- BGM loudness drift (D6) — audible inconsistency; newest = canonical.
- `sys.path.insert(0, r"E:\yt-shorts-kit")` hardcoded inside scripts vs
  PYTHONPATH documented in README — two mechanisms for the same thing.
- `python` on PATH is the WindowsApps stub; README commands assume a working
  `python`. (Environment note, not a code defect.)
- Per-script background generation bypasses the `check_backgrounds`
  perceptual-distinctness gate in some older scripts (gate lives in
  `background_generator.generate_backgrounds` only).

## Top task pool (ordered)

| Rank | Task | Why | Batch |
|------|------|-----|-------|
| 1 | Create `shorts_pipeline.py`: canonical narration (D1), SRT/stamp (D1), overlay chrome + font/fit_text/arrow (D2–D4), scene validation + concat (D7), ffmpeg mix with one loudness spec (D6) | Removes ~80% of duplicated lines; single place to change voice/mix/captions | B1 |
| 2 | Migrate all `build_*.py` narration+mix+chrome calls to `shorts_pipeline` | 34 call sites; mechanical once module exists | B2–B4 |
| 3 | Route per-script `generate_background` through `background_generator.generate_backgrounds` or a shared single-clip helper; delete 13 private copies | Gate coverage + one fallback policy | B3 |
| 4 | Machine check: pytest architecture test asserting `build_*.py` do not define `font`/`make_audio`/`loudnorm`/etc. and that mix params come from the module | Stops re-divergence | B2 (with module) |
| 5 | Resolve storm-cloud v1/v2: mark `build_storm_cloud.py` superseded or merge | Two builds of one episode | B4 |
| 6 | Mark deprecated drafts (ocean-blue variants, `ask_studio.py`, `build_short_piper.py`) with header notes; do not delete (documented evidence) | Findability without losing records | B4 |
| 7 | Add unit tests for `shorts_pipeline` pure parts (stamp, srt, mix filter string, scene validation) | Pipeline currently has zero tests | B2 |
| 8 | Central ytkit path helper (extend `detour_ffmpeg` pattern) | Two path mechanisms today | B4 |
| 9 | Authority table doc (`entropy/AUTHORITY.md` or docs/) + AGENTS.md link | Deliverable: "which to use when" | B5 |
| 10 | Before/after table + bug list in PROGRESS.md | Deliverable | B5 |
| 11 | Agent eval: 3 typical requirements, plan-only, check standard impl used | Deliverable | B5 |
| 12 | `voice_pitch_scan` / `rebuild_moon_reviewed` cross-imports: record; refactor only if touched by other batches | Fragile but low churn | record |
| 13 | BGM volume decision recorded in ADR (0.06 canonical; red_sprite 0.95 outlier — verify intent) | Needs one check of red_sprite commit | B1 |
| 14 | Review-tooling consolidation (D10) | Low value, thin wrappers; record only unless time remains | record |
| 15 | `.srt`/caption keyword-source unification | Captions are per-script data today; standard is "two keyword lines" — already data, not code | record |

## Compliance audit — scheduled uploads (2026-12-04, strict SPEC §4 rule)

Cross-referenced `out_en/upload_ids.json` publish dates, upload timestamps,
and each episode's background strategy. Only `rainbow` was rebuilt and
re-uploaded after the 2026-11-30 strict ruling; `storm_cloud`/`dew_point`
are held to 2027-03-01. **Every other future-dated upload still carries its
pre-ruling build.** Publication decisions are human-owned — nothing was
rescheduled by the agent.

### Non-compliant, still scheduled (20)

| Episode | Publish (JST) | Violation |
|---|---|---|
| iceberg | ~~2026-12-07~~ → held 2027-03-01 | Pillow-drawn backgrounds, not AI |
| blood_moon | 2026-12-09 | FreeVideo clip2/3 reused across 5 scenes |
| stars | 2026-12-12 | Pillow-drawn backgrounds |
| glass | 2026-12-14 | Pillow-drawn backgrounds |
| straw | 2026-12-16 | Pillow-drawn backgrounds |
| ice_floats | 2026-12-21 | single AI clip → frames (FRAME_TIMES) |
| lightning_thunder | 2026-12-23 | single clip → frames |
| hot_road_mirage | 2026-12-25 | single clip → frames |
| rainbow_order | 2026-12-28 | single clip → frames |
| mirror_flip | 2026-12-30 | single clip → frames |
| fog_cloud | 2027-01-01 | single clip → frames |
| soap_bubble_colors | 2027-01-04 | single clip → frames |
| star_twinkle | 2027-01-06 | single clip → frames |
| shadow_sharpness | 2027-01-08 | single clip → frames |
| sound_in_water | 2027-01-13 | single clip → frames |
| dark_sky | 2027-01-15 | single clip → frames; also reuses `ai_star_twinkle` clip |
| sunset | 2027-01-18 | FreeVideo clips reused (1,1,3,4,1) |
| cloud_float | 2027-01-20 | single clip → frames |
| moon_follow | 2027-01-22 | single clip → frames |
| polar_water | 2027-01-25 | single clip → frames |

### Compliant or held

- `rainbow` 2026-12-11 — rebuilt 2026-12-03, 7 distinct AI clips +
  `check_background_gate` (`assets/ai_rainbow/clip1-7.mp4`).
- `storm_cloud`, `dew_point` — held to 2027-03-01 pending compliant
  rebuild (see exception record).
- Already public (record only, cannot unschedule): moon, violet,
  ninjasat_thermosphere, ocean blue, clouds, deep sea.
- `red_sprite` — uploaded private, `publish_at` unset; uses per-scene
  distinct AI clips, so compliant anyway.

**Status 2026-12-04:** `iceberg` held to 2027-03-01 21:30 JST via
`upload_video.py schedule` (user-approved). Remaining 19 non-compliant
uploads still on their original dates — next earliest is `blood_moon`
2026-12-09. FreeVideo endpoint verified up (`queue_state (0,0)`).
Rebuild order recommendation: publish-date order starting with
iceberg → blood_moon → stars → glass → straw → January batch → sunset.
Per-episode action remains human-owned: hold via `schedule_video`, or
approve rebuild+reupload.

**Status 2026-12-05 (cont.):** all 19 non-compliant scheduled episodes
converted to the per-scene AI-clip pattern in one batch —
`blood_moon`, `stars`, `glass`, `straw`, `ice_floats`,
`lightning_thunder`, `hot_road_mirage`, `rainbow_order`, `mirror_flip`,
`fog_cloud`, `soap_bubble_colors`, `star_twinkle`, `shadow_sharpness`,
`sound_in_water`, `dark_sky`, `sunset`, `cloud_float`, `moon_follow`,
`polar_water`. Each keeps its reviewed narration text; SPEED changed
only where needed for the scene-length gate (glass 0.97, rainbow_order
0.95; others unchanged). Dropped per episode: Pillow diagram scenes,
`FRAME_TIMES` single-clip frame extraction, FreeVideo pool clip reuse,
and closing "final card" splits. Scene-bound exceptions recorded in each
file (straw/ice_floats/lightning `min_s`/`max_s`, dark_sky `max_s=9.5`).
`iceberg` still pending (held to 2027-03-01). Next: `--generate-bg` per
episode in publish-date order once the FreeVideo queue frees, then
rebuild + review + `upload --replace` (human approval per episode).

## Resolved: last two OFFENDERS (2026-12-03)

- `build_red_sprite.py` — migrated onto `shorts_pipeline`. Kept as
  documented exceptions (visible/audible changes need human sign-off):
  bespoke overlay (`scene_font`, Arial type system — renamed, not a
  `sp.font` copy), authored mix graph shape (`apad`/`atrim`,
  `dropout_transition=2`, `setpts` slow-fill instead of loop),
  `trim=False` to preserve its shipped timing behavior. **Resolved
  2026-12-04:** user approved converging the mix constants to ADR-0002 —
  the filter now uses `sp.BGM_VOLUME`/`sp.LOUDNORM`/`sp.LIMITER`
  (`alimiter=limit=0.7:attack=5:release=50:level=0`). Takes effect on
  next rebuild; the already-rendered video keeps its old mix.
- `build_storm_cloud_v2.py` — moved to `LEGACY_DRAFTS` (frozen record):
  its `bgN.png`-still composite violates SPEC §4; never a template.
- `OFFENDERS` is now empty; the ratchet guards all 29 active builds.
- `build_rainbow.py` was being migrated by the parallel session at last
  check; verify `git log` before touching it.

## Bugs found so far

- B1-a: BGM loudness inconsistency — 12 scripts render BGM at 0.10, 22 at
  0.06, and only 13 apply `alimiter`. Same music, different loudness per
  episode. Affects every video built by the 0.10 scripts (all pre-AI-bg
  era). Fix: single mix spec in `shorts_pipeline` (B1), migrate callers (B2+).
- B1-b: `build_red_sprite.py` uses `alimiter=limit=0.95` while the eight
  other limited builds use `limit=0.7` — and ~19 loudnorm builds apply no
  limiter at all. Verified: 0.95 was authored that way in `6e7ecc4`, not a
  later fix, so it is drift not intent. Canonical = ADR-0002 (`limit=0.7`).
  **Fixed 2026-12-04:** red_sprite's mix now interpolates
  `sp.BGM_VOLUME`/`sp.LOUDNORM`/`sp.LIMITER` (limit=0.7); only its graph
  shape (`apad`/`atrim`, `dropout_transition=2`) remains a recorded
  exception. Already-rendered video unchanged until rebuild.
- B1-c: `build_fv.py` hardcodes `range(5)` scene count and reads timings from
  `kokoro_scene_starts.json`; brittle but it is a frozen draft — record only.
- B1-d: narration/mix drift converged by migration — `cloud_float` gap 0.10 s
  / tail 0.6 s vs canonical 0.2/1.0; `ice_floats`, `mirror_flip`,
  `soap_bubble_colors` had no `alimiter` in their private mix. All now use
  `sp.make_audio` / `sp.audio_mix_filter`; takes effect on next rebuild.
- B1-e: `star_twinkle` scene-1 opening re-synthesis at speed 0.96 kept via
  `fit_opening` on `sp.synth_scene` (sanctioned per-scene exception).
