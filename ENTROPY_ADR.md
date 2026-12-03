# Entropy governance — ADRs

## ADR-001 — Standard episode build library lives in this repo as `short_build.py`

Status: accepted (2026-12-03)

Context: 35 per-episode `build_*.py` scripts duplicate the same pipeline (Kokoro narration, WAV join, SRT, Pillow overlays, ffmpeg scene render, concat+mix). ytkit already hosts truly shared machinery (ffmpeg_tools, freevideo, loudness, review, upload); episode assembly is project-specific.

Decision: create `short_build.py` at repo root — the single standard implementation for: fonts/fit_text, overlay card, Kokoro synth + WAV join, SRT, scene render (moving clip + overlay), concat list, final mux (narration+BGM loudnorm/alimiter), and the SPEC §2/§3 length checks. Per-episode `build_<slug>.py` keeps only episode data (SCENES, AI_PROMPTS/SEEDS, custom draw functions) and calls the library.

Consequences: a change to caption layout, BGM level, loudness chain, or length rule is made once. Legacy scripts are classified LEGACY and guarded by `tests/test_build_scripts.py`.

## ADR-002 — Legacy build scripts stay in place, classified, and guarded

Status: accepted (2026-12-03)

~30 `build_*.py` are frozen records of already-uploaded episodes (their media assets were deleted 2026-12-03) or superseded drafts (edge-tts/Piper voices, Pillow backgrounds banned by SPEC §4). Moving them would break paths referenced by `VIDEO_*.md` records and git history.

Decision: keep files in place; `tests/test_build_scripts.py` enforces a two-class registry — ACTIVE scripts must import `short_build` and may not redefine pipeline helpers; LEGACY scripts must be listed and documented in `IMPLEMENTATION_MAP.md`. New episodes must be ACTIVE.

## ADR-003 — BGM/narration mix standard

Status: accepted (2026-12-03)

Standard chain (matches newest builds): `[1:a]volume=1.0[narr];[2:a]volume=0.06[bg];amix=inputs=2:duration=first:dropout_transition=0,loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.7:attack=5:release=50:level=0[mix]`, BGM = `assets/bgm_maou/maou_bgm_piano12.mp3` (魔王魂 Piano 12, license in SPEC §5). Older `volume=0.10`/no-alimiter variants are legacy.

## ADR-004 — Background rule enforcement stays two-layered

`background_generator.generate_backgrounds` (one serialized FreeVideo job per scene, fallback pool of *clips*, generation_record.json) + `check_backgrounds.assert_distinct_backgrounds` on sample frames + build-time `clipN.mp4` existence check. `bgN.png` is never the on-screen background. No change to the rule itself; the library enforces the clip-composite path so new scripts cannot regress to stills.
