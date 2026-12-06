# Produced Short — "Icebergs Look Blue Even Though Snow Looks White #Shorts"

Status: built and machine-checked 2026-11-27/28, reviewed 2026-11-28. Uploaded as private via the YouTube Data API on 2026-11-28, scheduled for 2026-12-07 21:30 JST (video ID `ciYJDDBXXGk`, https://www.youtube.com/shorts/ciYJDDBXXGk). Ninth episode for the channel.

Revision after review feedback: the first build used sky/ocean footage and BGM at 0.10. The fresh review found the background showed sky/ocean rather than snow/ice and that the BGM rose and masked narration after about 0:17. The second build replaced the background with purpose-drawn Pillow diagrams and lowered the BGM to 0.06. A later re-review found Kokoro's awkward pause on "U.S." around 0:22, so scene 4 was re-synthesized with "The United States Geological Survey" and fitted to the original scene span; the other four scenes, all scene timings, the diagrams and the 0.06 BGM are unchanged.

## Files

| File | What it is |
| --- | --- |
| `build_iceberg.py` | Build script (reused narration, purpose-drawn Pillow diagrams, ffmpeg image concat, BGM, SRT) |
| `out_en/iceberg_fv.mp4` | Built video, 1080x1920, 24 fps, 36.4 s, H.264 + AAC |
| `out_en/iceberg_script.md` | Source check table, five-scene script, keyword captions, Strategy check |
| `out_en/iceberg.srt` | Full narration subtitles timed from the actual audio; not burned in as visible subtitles |
| `out_en/iceberg_scene_starts.json` | Scene starts `[0.0, 3.62, 8.774, 16.744, 27.975]` and audio duration `36.383 s`, reused unchanged |
| `out_en/iceberg_narration.wav`, `out_en/iceberg_scene1.wav` … `iceberg_scene5.wav` | Kokoro narration from the first build, reused unchanged |
| `out_en/iceberg_overlay1.png` … `iceberg_overlay5.png` | Full-frame purpose-drawn diagram frames with heading card and two-line keyword captions |
| `out_en/iceberg_list.txt` | Image concat list with per-scene durations taken from the unchanged audio timings |
| `out_en/iceberg_description.md`, `out_en/iceberg_disclosure.md` | Description and "Altered or synthetic content" declaration text |

The obsolete `out_en/iceberg_scene1.mp4` … `iceberg_scene5.mp4` from the footage-based build were removed. They are not the video source.

## Sources (opened and read on 2026-11-27)

- NOAA National Ocean Service, "What color is an iceberg?" — https://oceanservice.noaa.gov/facts/iceberg-color.html
- NASA Science, "Flipped, Dirty, Amazing Icebergs" (2015-02-06) — https://science.nasa.gov/blogs/earth-matters/2015/02/06/flipped-dirty-amazing-icebergs/
- U.S. Geological Survey, "Why is glacier ice blue?" — https://www.usgs.gov/faqs/why-glacier-ice-blue
- National Snow and Ice Data Center, "Science of Snow" — https://nsidc.org/learn/parts-cryosphere/snow/science-snow

All four are secondary agency explainers. Exact quoted wording, claim mapping and primary/secondary status are in `out_en/iceberg_script.md` §1. "We did not check the original paper."

## Script and captions

Five scenes, 84 words. Opening states the contradiction without a question mark and uses "one meter", a number present in the checked NSIDC wording. Three sourced claims: NOAA (scene 3), NOAA + NASA (scene 4), U.S. Geological Survey (scene 4). Scene 5 separates "what we can say" from "what we cannot say yet" and returns to the opening idea. Burned-in captions are keyword-only, at most two lines per scene; the `.srt` carries the full narration for accessibility and is not uploaded as a visible subtitle track.

## Build details

- Voice: local Kokoro-82M `af_heart`, `en-us`, speed 0.88. Scene 4 was re-synthesized after changing "The U.S. Geological Survey" to "The United States Geological Survey"; only that scene WAV was regenerated. The new take was fitted with `atempo=0.984291` plus 204 silent samples to the original 11.03125 s scene span, then the five scene WAVs were joined with the original 0.2 s gaps and 1.0 s tail. `iceberg_narration.wav` is again exactly 36.383208 s, matching the unchanged `iceberg_scene_starts.json`; scenes 1, 2, 3 and 5 were not regenerated.
- Background: **purpose-drawn Pillow diagram frames made for this video**, one per scene: (1) snow surface with air bubbles and a 1 m scale, (2) bubble-rich snow beside compressed ice, (3) bubbles and crystal edges reflecting coloured rays equally, (4) dense ice with red fading along a path and blue returning, (5) a longer path with the share left unknown. No FreeVideo, no MiniMax H3, no AI-generated video, no real footage and no photo. The diagrams are not synthetic media; the voice is.
- No footage alteration is involved in this rebuild; the colour grade used in the discarded footage build is gone.
- Music: 魔王魂 "Piano 12" at **0.06** volume (lowered from 0.10 to stop it masking narration), mixed with narration and `loudnorm=I=-14:TP=-1.5:LRA=11`. Music is not synthetic.
- Fonts: Noto Sans JP Bold / Medium / Regular, as in the other episodes.
- Final video: H.264 yuv420p 24 fps; final audio: AAC 192 kbit/s.

## Verification performed (once, after the final audio fix)

Command: `ffprobe` stream/format fields plus `ffmpeg -v error -i out_en/iceberg_fv.mp4 -f null -`; `sed -n '13,16p' out_en/iceberg.srt` checked the revised wording. Earlier frame extracts at 2 s and 20 s were inspected and remain valid because the diagrams did not change.

| Check | Result |
| --- | --- |
| Duration | 36.400 s — inside the 30–45 s spec |
| Resolution | 1080x1920 |
| Frame rate | 24/1 fps (873 frames) |
| Full decode | exit 0, no errors |
| Video / audio codec | h264 / aac (96 kHz, mono after loudnorm) |
| Scene lengths | 3.62 s, 5.15 s, 7.97 s, 11.23 s, 8.43 s (unchanged) |
| SRT scene 4 wording | "The United States Geological Survey adds: longer path, bluer ice." at 00:00:16,744 → 00:00:27,875 |
| Frame at 2 s | Snow crystals, snow surface, bubbles and "1 m" scale visible; two-line caption strip clear |
| Frame at 20 s | Dense-ice diagram with fading red path and returning blue path; two-line caption strip clear |

Known deviation: scene 4 runs 11.23 s, above the 3–9 s scene target in `SPEC.md` §2, because the three named sources and the two-line caption limit are kept in one scene. A caption split would require regenerating the narration/scene timing; the assignment required those to stay unchanged. Scene 5 is 8.43 s and within target.

## Not performed

- Human listen-through and real-device safe-area check.
- Checking the original papers behind the four agency explainers.

## Pre-upload gate

Review: `out_en/review_google_video_iceberg.md` (verdict 修正必要). Findings adjudicated: keyword-only captions need not mirror full narration per SPEC §2; the small yellow-arrow/diagram overlap is cosmetic; UI overlap needs a real-device check, not a rebuild. Audio, diagrams, BGM and timing fixes from earlier reviews are in this build. No blocking change; upload permitted.
API verification: `videos.list` returned `privacyStatus=private`, `publishAt=2026-12-07T12:30:00Z`, `uploadStatus=processed`. The video ID is recorded in `out_en/upload_ids.json`.


## Rebuild (2026-12-06, SPEC 4 compliant)
PR #8 の Google AI レビュー修正を反映し、背景を AI 動画 (FreeVideo/MiniMax H3) に変換して再ビルド。出力: out_en/iceberg_fv.mp4 (5 scenes, 35.9s)。背景: assets/ai_iceberg/ (clip1-5.mp4)。ナレーション・タイミングは既存のものを再利用。
