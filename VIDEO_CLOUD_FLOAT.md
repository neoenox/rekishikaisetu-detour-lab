# Cloud float — build and verification record (2026-11-30)

## Result

- Title: **"Clouds Stay Up Because Their Droplets Are Tiny #Shorts"** — suggested title used verbatim, no question mark. Unknown/inside explanation pattern from the 2026-11-30 Ask Studio record.
- Target slot: **2027-01-20 21:30 JST**. Not uploaded, not scheduled, not reviewed by Google AI, not committed by this build.
- Files: `build_cloud_float.py`, `out_en/cloud_float_fv.mp4`, `out_en/cloud_float_script.md`, `out_en/cloud_float_description.md`, `out_en/cloud_float_disclosure.md`, `out_en/cloud_float.srt`, `out_en/cloud_float_scene_starts.json`, `assets/ai_cloud_float/`.
- Narration: 86 words, local Kokoro-82M `af_heart` (`en-us`, speed 1.06), 0.10 s gaps, 0.6 s tail. Numbers spelled out in speech; digits appear only in captions and documents. Music: 魔王魂 "Piano 12" at 0.06 volume, not synthetic.
- Background: seven different frames from an **already checked AI-generated** FreeVideo / MiniMax H3 sky clip with visible clouds. Heading/source cards, droplet markers, updraft arrows, labels, the can-say split and two-line keyword captions are overlays. No vector artwork, hand-drawn scenery, photo, stock image or real footage is background.

## Sources opened directly with `read`

All four URLs were opened on 2026-11-30 and every quoted passage below was confirmed in the page body. Two candidate URLs (`https://scied.ucar.edu/shortcontent/why-do-clouds-float`, `https://www.noaa.gov/jetstream/clouds/how-do-clouds-form`) returned 404 and are not cited. NASA and NOAA pages timed out on the first attempt and were read successfully on retry; no search snippet was used as evidence.

| Organization | URL | Exact wording used | Claim | Primary / secondary |
| --- | --- | --- | --- | --- |
| UCAR Center for Science Education, "Your Cloud Questions Answered" | https://scied.ucar.edu/kids/clouds-raindrops/cloud-questions | "A small cumulus cloud might look light and fluffy, but it's actually very heavy. It weighs about as much as a hundred elephants (550 tons)." / "Each cloud is made of millions of tiny water droplets. Each droplet is so small and light that it can float in the air. If some of those droplets grow larger, they'll get heavier and fall to the ground as raindrops." | Opening number and claim 1: heavy cumulus, tiny floating droplets, larger droplets fall | Primary for UCAR's own published wording; secondary for the physical claim (education page, not the original paper). |
| NOAA, National Environmental Satellite, Data, and Information Service, "What Makes It Rain?" (2025-08-27) | https://www.nesdis.noaa.gov/about/k-12-education/atmosphere/what-makes-it-rain | "Clouds are made of water droplets. Within a cloud, water droplets condense onto one another, causing the droplets to grow. When these water droplets get too heavy to stay suspended in the cloud, they fall to Earth as rain." / "When they get too heavy to stay suspended in the cloud, even with updrafts within the cloud, they fall to Earth as rain." | Claim 2, scene 3: updrafts help hold droplets; too heavy, and they fall | Primary for NOAA's own published wording; secondary for the physical claim (K–12 explainer, not the original paper). |
| NASA, Global Precipitation Measurement mission, "Frequently Asked Questions" | https://gpm.nasa.gov/education/faq | "Precipitation forms when cloud droplets or ice particles in cloudsgrow and combine to become so large that the updrafts in the clouds can no longer support them, and they fall to the ground." (no space in "cloudsgrow" on the page) / "even a cloud that looks impenetrably dark is almost entirely made of dry air." | Claim 3, scene 4: droplets and ice grow until updrafts cannot support them | Primary for NASA GPM's own published wording; secondary for the physical claim (FAQ, not the original paper). |
| UCAR Center for Science Education, "Clouds and How They Form" | https://scied.ucar.edu/learning-zone/clouds/how-clouds-form | "Clouds are made of water droplets or ice crystals that are so small and light they are able to stay up in the air." / "As air rises it cools and decreases pressure, spreading out." | Corroboration only; no separate narrated claim | Primary for UCAR's own published wording; secondary for the physical claim (education page, not the original paper). |

**We did not check the original paper.** Original paper: not checked. No number was calculated by us: 550 tons is quoted from the UCAR page. At most three sourced claims are used: UCAR (scenes 1–2), NOAA NESDIS (scene 3), NASA GPM (scene 4). Scene 5 separates **what we can say** (tiny droplets and rising air keep clouds up) from **what is not in the checked sources** (one single fall threshold) and carries "Original paper: not checked". Scene 6 returns to the opening contradiction. The second hook (updrafts) starts at 12.007 s; this is a placement hypothesis from `ASK_STUDIO_STRATEGY.md`, not a retention finding. The number is not in the fixed title, so the first frame carries "550 tons, still up" as the recorded deviation.

## AI background generation (one attempt failed; checked clip reused)

- Intended prompt: "vertical 9:16 cinematic view of a single fluffy white cumulus cloud floating high in a pale blue sky, soft rounded cloud edges, gentle sunlight, very slow upward drift of tiny mist droplets, calm still camera, no people, no animals, no text, no letters, no watermark, no logos, no rain, no thunder, no forest, no ground".
- Profile: one low-memory FreeVideo job only, 320x576, 4.0 s, `quality='fastest'`, `base_steps=4`, seed 20270120.
- `freevideo.queue_state()` could not connect to the local ComfyUI endpoint (`URLError`, WinError 10061: connection refused). **No job was submitted**, and no second generation was attempted under the one-job rule. The full attempt and error are in `assets/ai_cloud_float/generation_record.json`.
- **Deviation (recorded as required):** the checked AI-generated FreeVideo / MiniMax H3 sky clip `assets/ocean2500/sky/clip1.mp4` (verified in the violet and moon builds on 2026-11-27) was copied to `assets/ai_cloud_float/cloud_float_reused_clip.mp4`. Seven frames at 0.2, 0.8, 1.4, 2.0, 2.6, 3.2 and 3.8 s were extracted at 1080x1920 to `assets/ai_cloud_float/bg1-7.png`; each scene uses a different frame. Visual check: white clouds in a blue sky, no people, text or logos; a tiny cyan artefact present in the source clip remains in the AI background and is not an overlay. No vector art was substituted. The clip is illustration, not evidence for any claim. FreeVideo code and MiniMax H3 weight licences are recorded in `SPEC.md` §5.
- Fog-forest frames from `assets/ai_fog_cloud/fv_clip.mp4` were used in an earlier assembly but a chat review found them off-topic for a cumulus-cloud episode. They were removed from `assets/ai_cloud_float/` and the final file was assembled again from the checked sky frames; no frame from the fog clip is in the final video.

## Build details

- Final assembly command: `PYTHONPATH=E:\yt-shorts-kit C:/Users/neoen/AppData/Local/Programs/Python/Python312/python.exe build_cloud_float.py`
- Voice: local Kokoro-82M `af_heart`, Apache 2.0, speed 1.06, synthesized scene by scene. Organization names and numbers are spelled out in narration text for Kokoro; 魔王魂 "Piano 12" mixed at 0.06 with `loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.7:attack=5:release=50:level=0`. Music is not synthetic; no AI arrangement or training.
- Fonts: Noto Sans JP Bold / Medium / Regular, installed on Windows. Assembly: ffmpeg image concat with per-scene durations from the actual audio, `scale=1080:1920,fps=24`, H.264 yuv420p, AAC 192 kbit/s.
- Scene starts measured from narration: 0, 5.903, 12.007, 18.444, 24.379 and 32.616 s; closing card starts at 34.416 s and runs to the end. Scene spans 5.903, 6.104, 6.437, 5.935, 8.237 and 3.192 s, all inside the 3–9 s rule.
- Timing adjustment: the first assembled version had a 36.008 s narration (0.8 s tail); the tail was reduced to 0.6 s and the final file assembled again. No narration text or source claim changed. After the background swap below, the final file was assembled once more; only this final file is verified on this page.

## Verification

| Check | Result |
| --- | --- |
| `ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames -show_entries format=duration,size` | Exit 0; `codec_name=h264`, `width=1080`, `height=1920`, `r_frame_rate=24/1`, `nb_frames=861`; AAC audio present; container duration **35.900 s**, size 1,602,815 bytes |
| Full decode (`ffmpeg -v error -i out_en/cloud_float_fv.mp4 -f null -`) | Exit 0, no decode errors, 861 frames decoded |
| Length rule | 35.900 s container / 35.808 s narration, inside **32–36 s** (and SPEC's 30–45 s) |
| Loudness (`ebur128=peak=true`) | I = -16.3 LUFS, LRA 2.0 LU, true peak **-2.8 dBFS** (≤ -1.0 dBFS) |
| Narration timing | Scene starts in `out_en/cloud_float_scene_starts.json`; SRT starts match to the ms (`out_en/cloud_float.srt`); closing card from 34.416 s with `Original paper: not checked` through the end |
| Visual spot check | `out_en/cloud_float_qc_2.png`, `_qc_14.png`, `_qc_25.png` and `_qc_35.png` show different AI sky frames with visible clouds, heading/source cards, the 550-ton scale card, droplet markers, updraft arrows, the can-say / not-in-sources split, two-line affirmative keyword captions and `Original paper: not checked` on the final card, inside the desktop safe-area estimate. The "tiny drops" label was moved clear of the arrow before assembly. On-device smartphone check remains open. |
| Captions | Burned-in text stays two keyword lines per scene; the full-narration SRT is for accessibility and is not uploaded as a visible subtitle track |

## SHA-256 records

| File | SHA-256 |
| --- | --- |
| `out_en/cloud_float_fv.mp4` | `fa1734dfe66505572cfdca11c801ee6e29e5eb06566633221232e4f11a3c4ec1` |
| `build_cloud_float.py` | `d9c97409911fc969b724d5da75b9c17eddb08c7a23c3f9bcb51652b9f8ab3e46` |
| `out_en/cloud_float_script.md` | `366013cd14e5ef975c514390c8907249b0720fd27c90e781bfba5376ff761b14` |
| `out_en/cloud_float_description.md` | `df5234724c9a95f8977a049f17bf9d7fb1506d209d3f33b9516c0d879f15c6cd` |
| `out_en/cloud_float_disclosure.md` | `7ad0cf555715e4cf3ab78b035f4ec031ae7baaa47a014a352e4a198d59e6ab40` |
| `out_en/cloud_float.srt` | `7cacc4faf44c4de5f572ed1666b059e332ab172d9e12860d1cd9d08dacbb591c` |
| `out_en/cloud_float_scene_starts.json` | `664ad6e211df3bc75b0013030fd6bbac351fe22ec257d94d28b2a06000f3e2fe` |
| `assets/ai_cloud_float/cloud_float_reused_clip.mp4` | `3d832ffcdcfb020be793ac4d077e42950d5ae926726c7d368782bc41f8943025` |
| `assets/ai_cloud_float/generation_record.json` | `7949a6ae7df87c3a80a063c3aa0228f0b82a67ea78e3c28d631185c4d3c0e14a` |
| `assets/ai_cloud_float/bg1.png` | `356445481cb3f6f5b60b9a6868a8908cc61cf3168cab98b49c95c2d726886315` |
| `assets/ai_cloud_float/bg4.png` | `a4463ccf1818b4d359b732686827ef5825883f542b740d6c6704051fdc7f0147` |
| `assets/ai_cloud_float/bg7.png` | `78eaf617c97dd6c1efe3b8e70d0a12020ca38a17b225921e3b944f9949f52deb` |

## Gate (2026-11-30)

- Chat review of the final file: `out_en/review_chat_cloud_float.md` — no blocking change; upload permitted. Reviewed from local contact sheet and source table; no Google AI upload.
- Machine checks pass: 1080x1920, 24 fps, 35.900 s, full decode, peak -2.8 dBFS.
- Upload: done; private, scheduled 2027-01-20 21:30 JST, video ID `LpS9M3IPxJI`.
- Synthetic-content declaration: audio yes (Kokoro `af_heart`), visuals AI-generated FreeVideo / MiniMax H3 sky/cloud frames, music not synthetic (魔王魂). API sets `containsSyntheticMedia=True`; Studio visual checks remain waived in this environment.
- Human gates before publishing: listen through the video and check the smartphone safe area. Record 16 h / 24 h metrics after publication; tag as unknown/inside explanation, no-question-mark title, 35.9 s length.
- Publication slot: 2027-01-20 21:30 JST.
API verification: `videos.list` returned `privacyStatus=private`, `publishAt=2027-01-20T12:30:00Z`, `uploadStatus=uploaded`.
