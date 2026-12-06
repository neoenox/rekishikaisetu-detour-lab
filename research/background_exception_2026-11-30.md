# Background-rule exception — 2026-11-30

## Update 2026-11-30 (same day)

The FreeVideo launcher opened port 8188 asynchronously; `queue_state()` later returned `(0, 0)`. Distinct-frame generation for storm cloud is now running. The blocker below records the initial state; it no longer applies once a compliant set is generated. The sections below are updated as the rebuild proceeds.

The launcher exe exits without opening the port, but `comfy-launcher.json` records the embedded interpreter. ComfyUI was started directly with `E:\FreeVideo\runtime\FreeVideo-engine\envs\comfyui-e0766581f8a2729a\Scripts\python.exe E:\FreeVideo\runtime\ComfyUI\main.py`; `queue_state()` then returned `(0, 0)`. The first storm job succeeded, the second hit `server_down` when that process ended; generation resumed after the direct start and now skips already-generated frames.

## Publication hold (2026-11-30)

Both private uploads were rescheduled through `upload_video.schedule_video()` to **2027-03-01 21:30 JST** (`2027-03-01T12:30:00.000Z`):

- Storm cloud `C1i2N2w5wyc` — moved from 2026-12-18 21:30 JST.
- Dew point `cMay7_cKSvI` — moved from 2027-01-11 21:30 JST.

Owner: The Detour Lab agent. Reminder: review this exception and either confirm a compliant replacement upload or move the hold again before **2027-02-15**. The hold date is not a release approval.

## Decision

The user approved the strict interpretation of `SPEC.md` §4 on 2026-11-30: distinct frames from one AI-generated clip do **not** count as different backgrounds inside one Short. Storm cloud (`C1i2N2w5wyc`, scheduled 2026-12-18 21:30 JST) and dew point (`cMay7_cKSvI`, scheduled 2027-01-11 21:30 JST) are therefore non-compliant until rebuilt with perceptually distinct AI backgrounds.

## Blocker

- `ytkit.freevideo.queue_state()` raised `URLError: [WinError 10061]`; nothing listens on port 8188.
- `E:/FreeVideo/FreeVideo.exe` exited with code 0 without opening the endpoint.
- No pre-vetted pool of theme-compatible, mutually distinct AI assets exists for either video. The only checked assets for these topics are frames from the same single clip per video.
- The approved fallback rule (`AGENT_TEAM.md:39`, `SPEC.md` §4) therefore requires stopping, recording this exception, and not publishing a non-compliant build. No vector art, photo, drawn diagram or same-clip frame may be substituted.

## Evidence of non-compliance

| Video | Current backgrounds | Measurement |
| --- | --- | --- |
| Storm cloud | `assets/ai_storm/bg1-6.png` | Same field, horizon, person and light shaft; bottom 32% pixel-identical across `bg1/bg3/bg6` (full-resolution MAE 0.00). |
| Dew point | `assets/ai_dew_point/bg1-7.png` | Same grass blades and droplet arrangement across all seven frames; full-resolution MAE 2.6–4.0 / 255. |

## Actions not performed

- No new FreeVideo job was submitted.
- No background frame, video file, description, or upload was replaced.
- Publication schedules were changed to the hold date above; no old ID was deleted. Until replaced, both uploads remain non-compliant and must not be allowed to go public.
- No AI review was run against a compliant build; such a review would be meaningless here.

## Required before release

1. Bring the FreeVideo endpoint up, or supply a pre-vetted pool of distinct, theme-compatible AI frames/clips in `assets/ai_storm/` and `assets/ai_dew_point/`.
2. Check `queue_state()`, then generate one job at a time; on RAM-guard or connection failure switch to an unused pre-vetted asset and record it.
3. Run `python check_backgrounds.py assets/ai_storm/bg*.png` and `python check_backgrounds.py assets/ai_dew_point/bg*.png`; both must pass.
4. Rebuild, QC (full decode, loudness, visual spot check), run the AI review with the corrected `AI_REVIEW_PROMPT.md`, then reupload, delete the old IDs, update the schedules and all records/hashes.
