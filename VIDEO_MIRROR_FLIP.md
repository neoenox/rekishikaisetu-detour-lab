# Mirror flip — build and verification record (2026-11-29)

## Result

- Title: "A Mirror Does Not Swap Left and Right #Shorts" — no question mark. Suggested title used verbatim; the checked number is in the opening sentence instead of the title.
- Target publication slot: 2026-12-30 21:30 JST. Final build reviewed by parent; upload pending.
- Script: `out_en/mirror_flip_script.md`. Build: `build_mirror_flip.py`.
- Final file: `out_en/mirror_flip_fv.mp4`.

## Sources opened

| Organization | URL | Exact wording used | Role |
| --- | --- | --- | --- |
| Exploratorium (museum), Science Snack "Mirror Reversal" | https://www.exploratorium.edu/snacks/mirror-reversal | "Many people believe that mirrors reverse left and right, but not up and down. Actually, they don't do either." / "They actually reverse in and out. Another way to think about it is that mirrors reverse front and back." / "Text looks reversed to us in mirrors because of this back-to-front reversal. In a reflection, the backside of the text is facing you, instead of the usual front side." | Primary for the museum's own published wording; secondary for the physical claim (education page, not the original paper). Claims 1 and 3 |
| Purdue University, Department of Physics and Astronomy, Demo 7A-03 | https://www.physics.purdue.edu/demos/display_page.php?item=7A-03 | "This misconception results from our interpretation of what we see when we look in a mirror, because we are bilaterally symmetrical (for the most part). This demonstration helps clarify the concept that a mirror reverses an image front-to-back, not left-to-right." / "when you move your hand toward the mirror, the image moves in the opposite direction!" | Primary for the department's own demo wording; secondary for the physical claim (teaching demo page, not the original paper). Claim 2 and scene-2 demonstration |
| Physics FAQ, University of California, Riverside, "Do Mirrors Reverse Left and Right?" | https://math.ucr.edu/home/baez/physics/General/Mirrors/mirrors.html | "there is only one direction singled out for a flat mirror, being the direction perpendicular to its surface." / "So mirrors reverse in-out, and that's all they can ever do." | Secondary (FAQ hosted on a university server, not an official department page or the original paper). Opening number and support for claim 1 |

All three URLs were opened directly with `read` on 2026-11-29. A University of Maryland lecture-demonstration page (`https://lecdem.physics.umd.edu/l/l2/l2-07.html`) returned HTTP 404 and is not used. **Original paper: not checked.** We did not check the original paper. No number was calculated by us; "one direction" is quoted from the UC Riverside Physics FAQ.

## Structure

Six scenes, 100 narration words. Claim count is three: Exploratorium + UC Riverside front-back reversal (scene 1), Purdue's interpretation/bilateral-symmetry explanation (scene 3), and Exploratorium's backside-of-text explanation (scene 4). Scene 2 points toward the answer with the Purdue hand demonstration and adds no claim. Scene 5 separates **what we can say** from **what is not in checked sources** and carries "Original paper: not checked" in its source line. Scene 6 returns to the opening contradiction. On-screen captions stay two keyword lines per scene; `out_en/mirror_flip.srt` holds the full narration for accessibility and is not uploaded as a visible track.

The strategy deviation is recorded in the script: the suggested title has no number even though a checked number exists, so the number is in the opening sentence.

## AI background and overlays

One topic-appropriate vertical clip was generated on the now-free shared FreeVideo server with FlashML-org/FreeVideo (MiniMax H3) using the low-memory one-pass `fast` profile (384x704, 6 steps, no refine or upscale). Prompt: "vertical 9:16 cinematic shot of a tall silver wall mirror in a softly lit minimal room, subtle cool reflections on the glass, calm still camera, realistic AI-generated imagery, no text, no people, no logos"; seed 20261230; ComfyUI prompt ID `86fd9a77-eafa-4464-b56b-9658f798af22`; queue `(0 running, 0 pending)` before submission. The clip shows a silver mirror plane, no people and no text artifacts. Six frames were extracted to `assets/ai_mirror_flip/bg1-6.png` and are the only background media. An earlier reused sea-and-sky clip was superseded after review found it unrelated to mirrors, and its file was replaced by this generated clip. No vector art, photo, stock image or real footage was used. Heading cards, mirror-plane sketches, arrows, split panels and two-line keyword captions are Pillow overlays on those AI frames. The clip is an illustration only, not evidence for the claim.

## Verification

| Check | Result |
| --- | --- |
| Final build | One initial build plus corrective rebuilds: scene 1 was shortened from 10.782 s to 8.521 s to meet the 3–9 s scene rule; the final card gained "Original paper: not checked" and the three-organization source line; the unrelated reused background was replaced with a freshly generated AI mirror clip and the labels were naturalized. Final cut: 100 narration words; earlier cuts are superseded. |
| `ffprobe` | 1080x1920, 24 fps (`24/1`), h264, 991 frames, 41.300 s container duration — inside 30–45 s |
| Narration timeline | 41.266 s; scene starts 0, 8.5207, 12.9640, 20.3867, 27.8620, 35.7967 s; closing card at 37.5967 s from `out_en/mirror_flip_scene_starts.json`. Scene spans 8.52, 4.44, 7.42, 7.48, 7.94 and 5.47 s, all inside 3–9 s. |
| Second hook | Scene 2 starts at 8.521 s, close to the ~10 s hypothesis. This is a placement record, not a retention finding; the 16–24 h check is a parent/upload task. |
| Full decode | `ffmpeg -v error -i out_en/mirror_flip_fv.mp4 -f null -` exit 0, no decode errors |
| Loudness (ebur128) | I = -15.7 LUFS, true peak **-1.4 dBFS** (≤ -1.0 dBFS) |
| Visual spot check | `out_en/mirror_flip_qc_2s.png` shows the generated AI mirror-plane frame, "point in"/"points back" arrows, source line and two keyword caption lines. `out_en/mirror_flip_qc_31s.png` shows the we-can-say / not-in-sources split with "Original paper: not checked" in the source line. `out_en/mirror_flip_qc_39s.png` shows the closing "Front ↔ back" card with "Original paper: not checked" and "Source: Exploratorium / UC Riverside / Purdue". Smartphone safe-area check remains open. |
| Captions | `out_en/mirror_flip.srt` carries the full narration for accessibility; burned-in captions stay two keyword lines per scene; the SRT is not uploaded as a visible track |

SHA-256:

| File | SHA-256 |
| --- | --- |
| `out_en/mirror_flip_fv.mp4` | `cf532fb2d341d4fea7829361a1278c7a064532bc5a4bb449e01ce42d6024ded4` |
| `assets/ai_mirror_flip/mirror_flip_clip.mp4` | `f345b6375d65e7a35ed8556fece8a3d126e28808845e474d1879114f6b8ce961` |
| `out_en/mirror_flip_script.md` | `6ed3b038aa6ab7f2e50229d3c642981a9fc746da983dd84b766ed636e00a9802` |
| `out_en/mirror_flip_description.md` | `37c5752ea29ed722b2c929f103c0a44aa7468ef7455cc112e64956f5836ca408` |
| `out_en/mirror_flip_disclosure.md` | `3c643a9730dc4dae09a634180af5b9223ffaf275c1a8b956f65f820f7d750462` |
| `build_mirror_flip.py` | `20f2f8f10cae6a33d65a8034e641cc440851dede8d130b56865ee01e7eaf0486` |

## Gate (2026-11-29)

- Fresh review of the final file: `out_en/review_google_mirror_flip.md` (verdict 修正必要). Findings adjudicated: keyword-only captions, "Original paper: not checked", duplicate chapter-card text and the no-question-mark hook are SPEC/style. The earlier unrelated ocean background, source-line omission and label wording were fixed before this review; the remaining requests for a person/arrow animation are enhancements, not factual defects. UI overlap is a real-device check. No blocking change; upload permitted.
- Upload: done; private, scheduled 2026-12-30 21:30 JST, video ID `KK4YRyjao7k`.
- Synthetic-content declaration: audio yes (Kokoro), visuals AI-generated FreeVideo / MiniMax H3 mirror frames, music not synthetic (魔王魂). API sets `containsSyntheticMedia=True`; bsk is uninstalled, so no Studio visual check here.
- Human gates before publishing: listen through the whole video and check the smartphone safe area.
- Publication slot: 2026-12-30 21:30 JST.
API verification: `videos.list` returned `privacyStatus=private`, `publishAt=2026-12-30T12:30:00Z`, `uploadStatus=processed`.
