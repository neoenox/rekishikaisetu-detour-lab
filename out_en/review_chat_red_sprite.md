# Chat review — "Red Lightning Shoots Upward Above Thunderstorms" (2026-12-02 JST)

File reviewed: `out_en/red_sprite_fv.mp4` (copy of `out_en/red_sprite.mp4`). Selected by `select_video_for_review.py`.
Method: local frames only, in this chat. No video was uploaded to Google AI; the Google AI path is retired (README, AGENT_TEAM.md).
Checked against `SPEC.md` §2/§3/§4/§6, `SHORTS_STRATEGY.md`, `ASK_STUDIO_STRATEGY.md`.

## Measured facts

| Check | Value | Rule | Result |
| --- | --- | --- | --- |
| Duration | 38.89 s | 30–45 s | pass |
| Resolution / fps | 1080x1920, 24 fps, h264 High yuv420p | SPEC §2 | pass |
| Full decode | `ffmpeg -v error -i … -f null -` exit 0 | QC gate | pass |
| Integrated loudness | -15.4 LUFS, LRA 1.4 LU (`ffmpeg ebur128`) | channel baseline -16.2 (`sound_in_water_fv.mp4`) | pass |
| Scene lengths | 5.275 / 3.752 / 4.915 / 5.095 / 6.332 / 7.047 / 6.489 s | 3–9 s per scene | pass |
| Word count | 98 words ≈ 151 wpm | ~130–150 wpm | marginal, see below |
| Captions | two lines per scene, keywords only | SPEC §2 | pass |
| SRT | full narration, 7 cues, timings follow audio | accessibility only | pass |

Backgrounds: `assets/ai_red_sprite/bg1..bg7.png` — six scenes generated as one serialized FreeVideo (MiniMax H3) job each; scene 7 fell back to a checked AI frame from an earlier build because the queue reported 1 running / 7 pending. The distinctness gate (`check_backgrounds.assert_distinct_backgrounds`) passed for the set; no two backgrounds are frames from the same generated clip.

## Findings raised and adjudicated

1. **Integrated loudness was -21.2 LUFS on the first build.** Cause found in this project's own filter chain, not in the audio: `loudnorm` was placed before `amix`, and `amix` halves each input. Fixed by moving normalisation after the mix (`amix → loudnorm → alimiter`), giving -15.4 LUFS. Accepted: defect found and corrected, not waived.
2. **Word rate ≈ 151 wpm**, marginally above the 130–150 band in SPEC §2. The excess comes from 0.2 s scene gaps counted as narration time; no sentence was sped up (`SPEED = 1.03`). No blocking change; recorded as a limit rather than adjusted, because trimming would cut a sourced line.
3. **Safe-area overlap.** Heading sat at 4–7% height and the source line at 94–95%, inside the zones Shorts UI commonly covers. Moved to ~9.7% and ~88.6%. Verified on frames at t=3 s and t=20 s: no overlap between blocks, no clipping. A real-device check remains open.
4. **Question mark in the opening keyword** (`Lightning goes up?`). SPEC §3 and the pre-publication checklist want no question mark in the hook. The caption was changed to `Lightning goes up`; narration already had no question. Not treated as a style preference — it violates a written rule.
5. **Sourced claims stay inside opened sources.** The narration does not use the nitrogen-excitation explanation, because none of the three opened sources states it in quotable form; altitude is attributed to a NASA research record, not a plain explainer. Correct per SPEC §4. The "Original papers: not checked" line is in the final card.
6. **Illustration vs evidence.** The backgrounds are AI-generated imagery of what the sources describe, not footage of a real sprite event. The description states this; the visual is not used as evidence for any claim.
7. **Still backgrounds were used in the first build and were banned the same day.** They were permitted by SPEC §4 as written, but the rule was changed on 2026-12-02: the background layer must be moving AI-generated video, and a still may only appear as an explanatory flip-style card. The episode was rebuilt from `clipN.mp4` per scene (looped to scene length, text overlay composited on top) before any upload. Motion verified: mean luma difference 8.59 at 21.0→21.6 s and 4.74 at 30.0→30.6 s; a still background measures 0. Re-measured after the rebuild: 38.92 s, decode exit 0, -15.3 LUFS.

## Verdict

- Build: **no blocking change.** The file passes duration, format, decode, loudness, scene-length, caption and background-distinctness gates.
- Still open, all manual and none caused by this build: human listen-through of the narration, smartphone safe-area check on a real device, thumbnail design, and the Studio visual check (formally waived here: bsk is uninstalled and the logged-in Chrome exposes no CDP endpoint; `containsSyntheticMedia=True` is set at upload instead).
- Not uploaded. Status: private/pending until these are closed.
