# ADR log — entropy governance

## ADR-0001 — Canonical build pipeline lives in this repo, not ytkit

- Status: accepted (2026-12-03)
- Context: narration/overlay/mix code is copy-pasted across ~35 `build_*.py`.
  `ytkit` (`E:\yt-shorts-kit`) is shared with the Japanese channel project and
  is out of scope for this work.
- Decision: create `shorts_pipeline.py` in this repo as the single
  implementation for narration timing, SRT, overlay chrome, scene validation,
  concat list, and the final audio mix. Episode scripts keep only their data
  (SCENES, prompts, draw_* functions).
- Consequence: one place to change voice params, caption style, BGM level,
  loudness target. ytkit remains responsible for ffmpeg discovery, FreeVideo
  queue, and review plumbing.
- Compatibility: no external contract changes; build scripts are internal.

## ADR-0002 — Canonical audio mix spec

- Status: accepted (2026-12-03), pending red_sprite verification (B1-b)
- Decision: narration `volume=1.0`, BGM `volume=0.06`,
  `amix=inputs=2:duration=first:dropout_transition=0`,
  `loudnorm=I=-14:TP=-1.5:LRA=11`, `alimiter=limit=0.7:attack=5:release=50:level=0`.
  Rationale: matches the 12 newest builds; 0.10/no-limiter is the old drift.
- Open: `build_red_sprite.py` uses `alimiter=limit=0.95` — check whether
  deliberate before deleting that variant.

## ADR-0003 — Background generation has two sanctioned strategies

- Status: accepted (2026-12-03)
- Context: SPEC §4 requires moving AI-generated video backgrounds,
  perceptually distinct per scene, via serialized FreeVideo jobs.
- Decision: `background_generator.generate_backgrounds(prompts, seeds, ...)`
  is the canonical multi-clip path (per-scene prompts, fallback pool,
  distinctness gate). Scripts that use one clip with N extracted frames keep
  that strategy but must obtain frames through a shared helper; both paths
  record `generation_record.json`.
- Note: `research/background_exception_2026-11-30.md` records the user's
  strict ruling that frames from one clip are NOT distinct backgrounds.
  `background_generator.generate_backgrounds` (per-scene prompts → per-scene
  clips + distinctness gate + fallback pool) is the compliant path.
  Single-clip scripts must migrate to it for any future rebuild; existing
  scheduled uploads are governed by the exception record, not by this refactor.
