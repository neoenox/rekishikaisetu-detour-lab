# Implementation map — The Detour Lab

The authoritative "which implementation do I use for what" table. If you are
a person or an agent about to build/change a Short, start here. Enforced by
`tests/test_build_scripts.py` and unit-tested in `tests/test_short_build.py`.
See `ENTROPY_ADR.md` for why.

## Episode build pipeline

| Task | Use | Notes |
| --- | --- | --- |
| **Build a Short (standard)** | `short_build.py` + a per-episode `build_<slug>.py` | `build_<slug>.py` keeps ONLY: `SCENES` data, `AI_PROMPTS`/`AI_SEEDS`, episode-specific annotation `draw_*` functions, `--generate-bg`/`--audio-check` CLI. Everything else comes from `short_build`. |
| Narration (TTS) | `short_build.make_narration` / `synth_scene` | Kokoro `af_heart`, Apache 2.0 — the only adopted voice (SPEC.md §5, channel.toml). Never edge-tts or Piper for new videos. |
| WAV join + scene timings | `short_build.join_wavs` / `make_narration` | gap 0.2 s, tail 1.0 s; writes `<slug>_scene_starts.json`. |
| SRT (full narration) | `short_build.write_srt` | Timed from actual audio (SPEC.md §2). |
| Length checks | `short_build.check_lengths` (3–9 s/scene), `check_duration` (30–45 s; pass 25–28 only for the recorded Ask Studio test) | Called inside `build()`. |
| Overlay card (heading/source/2-line captions/footer) | `short_build.draw_scene_overlay` | Canonical layout; change it here, never per-script. Episode annotations go in the `draw=` callback. |
| Annotation primitives | `short_build.arrow`, `fit_text`, `font` | Arrows/labels are overlays, allowed by SPEC.md §4. |
| Background gate | `short_build.check_background_gate(bg_dir, count)` | Requires `bgN.png` (distinctness samples) AND `clipN.mp4` (moving backgrounds). Run `--generate-bg` first. |
| AI background generation | `background_generator.generate_backgrounds` | One serialized FreeVideo job per scene, fallback pool of clips, `generation_record.json`. Never hand-roll FreeVideo calls. |
| Background distinctness | `check_backgrounds.assert_distinct_backgrounds` | 96x171 grayscale MAE gate; also runnable as `python check_backgrounds.py bg1.png ...`. |
| Scene render (clip + overlay) | `short_build.render_scene` | `clipN.mp4` under transparent overlay — the ONLY compliant background path. `bgN.png` is never the background. |
| Multi-clip scene (e.g. two-shot hook) | see `render_two_shot` in `build_rainbow.py` | Episode-specific extension; keep local, do not copy into other scripts unless needed. |
| Final mux (narration + BGM + loudnorm) | `short_build.mux_final` | 魔王魂 Piano 12 at volume 0.06, `amix` + `loudnorm I=-14:TP=-1.5:LRA=11` + `alimiter` (ADR-003). |
| ffmpeg path | `short_build.ffmpeg()` → `detour_ffmpeg` → `ytkit.ffmpeg_tools` | Never hardcode an ffmpeg path. |

### Active build scripts (use/extend these as templates)

- `build_dew_point.py` — canonical example: SCENES + AI prompts + per-kind `draw_*` annotations.
- `build_storm_cloud.py` — canonical example with a final-card split (`FINAL_CARD`) and the recorded 25–28 s exception.
- `build_rainbow.py` — canonical example with a two-shot opening (`clips`/`cut` scene keys).

### Legacy build scripts (frozen — do NOT copy, do NOT run for new work)

These are records of already-uploaded episodes or superseded drafts. Their
media assets were removed on 2026-12-03; several predate the moving-background
rule (SPEC.md §4) or use unadopted voices. Listed so the guard test can tell
them apart from active scripts:

`build_blood_moon.py`, `build_cloud_float.py`, `build_clouds.py`,
`build_dark_sky.py`, `build_deepsea.py`, `build_fog_cloud.py`, `build_fv.py`,
`build_glass.py`, `build_hot_road_mirage.py`, `build_ice_floats.py`,
`build_iceberg.py`, `build_lightning_thunder.py`, `build_mirror_flip.py`,
`build_moon.py`, `build_moon_follow.py`, `build_ninjasat_thermosphere.py`,
`build_polar_water.py`, `build_rainbow_order.py`, `build_red_sprite.py`,
`build_shadow_sharpness.py`, `build_short.py`, `build_short_kokoro.py`,
`build_short_kokoro_high.py`, `build_short_piper.py`,
`build_soap_bubble_colors.py`, `build_sound_in_water.py`,
`build_star_twinkle.py`, `build_stars.py`, `build_storm_cloud_v2.py`,
`build_straw.py`, `build_sunset.py`, `build_violet.py`

Known non-compliant legacy scripts (see ENTROPY_PROGRESS.md bugs):
`build_ninjasat_thermosphere.py` and `build_storm_cloud_v2.py` composite
`bgN.png` stills as the background — SPEC §4 violation pattern; do not reuse
that code path.

## Review / upload / ops tooling

| Task | Use | Notes |
| --- | --- | --- |
| Script review (ChatGPT + Google AI) | `script_review.py` | `python script_review.py <slug> [--target chatgpt|google] [--path file]` |
| Upload to YouTube | `upload_video.py` | `auth` / `whoami` / `upload <slug> --schedule`. Records to `out_en/upload_ids.json`. |
| Pick next video for review | `select_video_for_review.py` | Ignores reviewed/derived files; see `out_en/video_review_runbook.md`. |
| Local video review prompt | `review_video_local.py` | Project-specific English review prompt via ytkit. |
| `script_review_video.py` | legacy wrapper around `ytkit.review` for video review via browser | Prefer chat-based local review (README §Video review status). |
| `ask_studio.py` | **unsupported, unused** (README) | Do not run; bsk is uninstalled. |
| `voice_pitch_measure.py` / `voice_pitch_scan.py` | one-off voice experiments | Not part of the pipeline. |
| `rebuild_moon_reviewed.py` | one-off rebuild record | Frozen. |

## Configuration

- `channel.toml` — channel identity, voice credit, BGM credit, fonts. `[bgm].file` currently points outside the project; scripts use `short_build.BGM_PATH` (`assets/bgm_maou/maou_bgm_piano12.mp3`) — see ENTROPY_TASKS #8.
- `SPEC.md` — format/evidence rules. §4 background rule is enforced by `check_background_gate` + `background_generator`.
- `AGENT_TEAM.md` — who does what; §繰り返さない失敗 has the production rules agents must not relearn the hard way.

## How the rules are enforced mechanically

- `tests/test_build_scripts.py` — every `build_*.py` must be ACTIVE (imports
  `short_build`, no pipeline helpers redefined) or LEGACY (listed above).
  A new script that copies the old boilerplate fails this test.
- `tests/test_short_build.py` — pins the standard pipeline's behavior
  (SRT timing, WAV join, length checks, API surface).
- `check_backgrounds.assert_distinct_backgrounds` + `check_background_gate` —
  distinct moving backgrounds per scene, stills rejected as background.
- Run: `python -m unittest discover -s tests -v` (Python 3.12;
  `PYTHONPATH=E:\yt-shorts-kit` for modules that need ytkit).
