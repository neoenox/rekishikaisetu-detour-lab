# Authority — which implementation to use for what

The authoritative "which implementation do I use" table for The Detour Lab.
Enforced by `tests/test_architecture.py` (AST ratchet: build scripts may not
redefine pipeline helpers) and `tests/test_shorts_pipeline.py`.
Decisions: `entropy/ADR.md`. Progress/bugs: `entropy/PROGRESS.md`.

## Episode build pipeline — standard: `shorts_pipeline.py`

Every new `build_<slug>.py` keeps ONLY episode data (`SCENES`, `AI_PROMPTS`,
`AI_SEEDS`) and episode-specific `draw_*` annotation functions. Everything
else is imported:

| Task | Use | Notes |
| --- | --- | --- |
| Narration (TTS) | `sp.make_audio(scenes, slug, speed=...)` / `sp.synth_scene` | Kokoro `af_heart`, Apache 2.0 — the only adopted voice (SPEC §5). Trims leading silence and frame-fits each scene WAV. |
| WAV join + timings | `sp.assemble_audio` (via `make_audio`) | gap 0.2 s, tail 1.0 s; writes `<slug>_scene_starts.json`. |
| SRT (full narration) | `sp.make_srt` / `sp.srt_text` | Timed from actual audio (SPEC §2). |
| Length checks | `sp.check_scene_lengths` (3–9 s), `sp.check_duration` (30–45 s; pass 25–28 only for the recorded Ask Studio test) | |
| Overlay chrome (heading panel, 2-line captions, footer) | `sp.scene_overlay_png(scene, path, draw=...)` / `sp.draw_chrome` / `sp.chrome_png` | Canonical layout; `panel="lower"` variant exists for episodes whose art occupies the top. Episode annotations go in `draw=`. |
| Annotation primitives | `sp.arrow`, `sp.fit_text`, `sp.font` | Arrows/labels are overlays, allowed by SPEC §4. |
| Background gate | `sp.check_background_gate(bg_dir, count)` | Requires distinct `bgN.png` samples AND `clipN.mp4` per scene. `bgN.png` is never the background. |
| AI background generation | `background_generator.generate_backgrounds` | One serialized FreeVideo job per scene, clip fallback pool, `generation_record.json`. |
| Background distinctness | `check_backgrounds.assert_distinct_backgrounds` | Also runnable as `python check_backgrounds.py bg1.png ...`. |
| Scene render (clip + overlay) | `sp.render_scene` | The ONLY compliant background path (moving clip + transparent overlay). |
| Multi-clip scene (two-shot hook) | `render_two_shot` in `build_rainbow.py` | Episode-specific; keep local unless another episode needs it. |
| Final mux (narration + BGM) | `sp.mux_final(video_paths, audio, out, list_path=...)` | 魔王魂 Piano 12 @ 0.06, `audio_mix_filter` (loudnorm + alimiter, ADR-0002). |
| ffmpeg path | `sp.ffmpeg()` → `detour_ffmpeg` → `ytkit.ffmpeg_tools` | Never hardcode an ffmpeg path. |
| ytkit imports | `sp.ensure_ytkit()` | For `ytkit.freevideo` etc. inside generation helpers. |

### Active build scripts (templates to copy structure from)

- `build_dew_point.py` — canonical: SCENES + prompts + per-kind `draw_*`.
- `build_storm_cloud.py` — canonical: `FINAL_CARD` split + recorded 25–28 s exception.
- `build_rainbow.py` — canonical: two-shot opening (`clips`/`cut` keys).
- `build_dark_sky.py` — migrated example using `panel="lower"` chrome.
- `build_red_sprite.py` — migrated, but keeps recorded exceptions: bespoke
  `scene_font` overlay (Arial type system), mix graph shape (`apad`/`atrim`,
  `dropout_transition=2`) and `setpts` slow-fill scene render. Its mix
  constants now come from `sp.BGM_VOLUME`/`sp.LOUDNORM`/`sp.LIMITER`
  (canonical `limit=0.7`, converged 2026-12-04). Do not "fix" the remaining
  divergences silently (entropy/TASK_POOL.md).

### Legacy build scripts — frozen records, do NOT copy or run

`tests/test_architecture.py` `OFFENDERS` is the migration baseline (shrink
only); `LEGACY_DRAFTS` are exempt forever. Frozen scripts are records of
already-uploaded episodes; their media assets were removed 2026-12-03 and
several predate the moving-background rule (SPEC §4) or use unadopted voices.
Non-compliant patterns found in legacy scripts (see PROGRESS bugs):
`build_ninjasat_thermosphere.py` and `build_storm_cloud_v2.py` composite
`bgN.png` stills as the background — never reuse that path.

## Review / upload / ops tooling

| Task | Use | Notes |
| --- | --- | --- |
| Script review | `script_review.py` | ChatGPT + Google AI via ytkit.review |
| Upload | `upload_video.py` | `auth` / `whoami` / `upload <slug> --schedule` |
| Next video for review | `select_video_for_review.py` | see `out_en/video_review_runbook.md` |
| Local video review prompt | `review_video_local.py` | project-specific English prompt |
| `script_review_video.py` | ytkit.review video wrapper | chat-based local review preferred (README) |
| `ask_studio.py` | **unsupported, unused** | do not run (README) |
| `voice_pitch_*.py`, `rebuild_moon_reviewed.py` | one-off experiments/records | not pipeline |

## Configuration

- `channel.toml` — identity, voice/BGM credits, fonts. `[bgm].file` points
  outside the project; the real path is `sp.BGM` = `assets/bgm_maou/maou_bgm_piano12.mp3` (see PROGRESS bugs).
- `SPEC.md` — format/evidence rules; §4 background rule enforced by
  `check_background_gate` + `background_generator`.
- `AGENT_TEAM.md` — roles; end of file has the "do not relearn" rules.

## Mechanical enforcement

- `tests/test_architecture.py` — AST ratchet: no new pipeline-helper
  definitions in `build_*.py`; OFFENDERS baseline may only shrink.
- `tests/test_shorts_pipeline.py` — pins pipeline behavior (SRT, audio
  assembly, mix filter, chrome render).
- `check_background_gate` + `assert_distinct_backgrounds` — distinct moving
  backgrounds per scene.
- Run: `PYTHONPATH=E:\yt-shorts-kit python -m pytest tests/ -q`
  (use `C:\Users\neoen\AppData\Local\Programs\Python\Python312\python.exe`;
  `python` on PATH is the WindowsApps stub).
