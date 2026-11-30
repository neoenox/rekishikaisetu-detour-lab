# Ice floats — build and verification record (2026-11-29)

## Result

- Title: "Ice Floats Because Water Expands When It Freezes #Shorts" — no question mark. Assigned title used verbatim; the checked number is in the opening sentence instead of the title.
- Target publication slot: 2026-12-21 21:30 JST. Uploaded as private via the YouTube Data API on 2026-11-29 (video ID `1o9XS-zc69E`, https://www.youtube.com/shorts/1o9XS-zc69E).
- Script: `out_en/ice_floats_script.md`. Build: `build_ice_floats.py`.
- Description and declaration drafts: `out_en/ice_floats_description.md`, `out_en/ice_floats_disclosure.md`.
- Final file: `out_en/ice_floats_fv.mp4`.
- Status: **built, machine-checked, reviewed and uploaded as private on 2026-11-29.**

## Sources opened

| Organization | URL | Exact wording used | Role |
| --- | --- | --- | --- |
| U.S. Geological Survey (USGS), Water Science School | https://www.usgs.gov/water-science-school/science/water-density | "Upon freezing, the density of ice decreases by about 9 percent." / "The lattice arrangement allows water molecules to be more spread out than in a liquid, and, thus, ice is less dense than water." | Secondary for the physical claim (agency education page, not the original paper); primary for the agency's wording |
| Pennsylvania State University, EARTH 111 | https://courses.ems.psu.edu/earth111/node/842 | "Water expands when it freezes making it less dense than the water from which it freezes. In fact, its volume is a little over 9% greater (or density ca. 9% lower) than in the liquid state." / "...the molecules are held farther apart in the solid form (ice) than in the liquid." | Secondary (university course page, not the original paper) |
| SERC / InTeGrate, "Thermal Expansion and Density" | https://serc.carleton.edu/integrate/teaching_materials/water_science_society/student_materials/842 | "Water expands when it freezes making it less dense than the water from which it freezes." | Secondary mirror; confirmation only, no separate claim |

All three URLs were opened directly with `read` on 2026-11-29. **Original paper: not checked.** We did not check the original research paper behind these education pages. No number was calculated by us.

## Structure

Six scenes, 100 narration words after the review fixes. Claim count is three: USGS density drop (scene 1), Penn State expansion and volume (scene 3), and the open lattice shared by USGS and Penn State (scene 4). Scene 2 points toward the crystal without adding a claim. Scene 5 separates **what we can say** from **what is not in the checked sources** and carries "Original paper: not checked" in its source line. The scene-6 closing card returns to the ice-float/expansion visual. On-screen captions stay two keyword lines per scene; `out_en/ice_floats.srt` holds the full narration for accessibility and is not uploaded as a visible track.

The strategy deviation is recorded in the script: the assigned title has no number even though a checked number exists, so the number is in the opening sentence.

## AI background and overlays

One topic-appropriate 5.175 s vertical clip was generated on the existing FreeVideo server with FlashML-org/FreeVideo (MiniMax H3) using the low-memory one-pass `fast` profile (384x704, 6 steps, no refine or upscale). Prompt: "vertical 9:16 cinematic macro shot of clear ice cubes slowly floating and turning in dark blue water, soft cold light, gentle ripples, realistic AI-generated imagery, no text, no people, no logos"; seed 20261221; ComfyUI prompt ID `2b859e1e-d0b7-4f2d-bec6-cf1a47c39659`. It was queued behind other agents' jobs on the shared server, not run in parallel. The local watcher timed out after 900 s while the server job was still queued, so the finished server output was copied from its run folder to `assets/ai_ice_floats/ice_floats_clip.mp4` and six 1080x1920 frames were extracted from it into `assets/ai_ice_floats/bg1.png` … `bg6.png`. Those six AI frames are the only background media. Heading/source panels, waterline and density arrows, molecule and hexagonal-lattice sketches, the can-say / not-in-sources split and the two-line keyword captions are Pillow overlays on those AI frames. No vector background, hand-drawn scenery, photo, stock image or real footage is used. The generated clip is an illustration, not evidence for the numbers.

## Verification

| Check | Result |
| --- | --- |
| Final build | One follow-up rebuild of `python build_ice_floats.py` after the fresh review; 100 narration words. The earlier cut is superseded. |
| `ffprobe` | 1080x1920, 24 fps (`24/1`), h264, 892 frames, 37.200 s container duration — inside 30–45 s |
| Narration timeline | 37.162 s; scene starts 0, 6.8509, 9.9116, 16.4809, 22.6278, 31.6518 s; closing card at 33.4518 s from `out_en/ice_floats_scene_starts.json`. Only scenes 1 and 4 were re-synthesised; both were time-fitted to their prior spans (9.134→6.651 s and 7.853→5.947 s), so scene starts moved by at most 0.007 s. |
| Second hook | Scene 2 starts at 6.851 s, earlier than the ~10 s hypothesis. This is a placement record, not a retention finding; the 16–24 h check is a parent/upload task. |
| Full decode | `ffmpeg -v error -i out_en/ice_floats_fv.mp4 -f null -` exit 0, no decode errors |
| Loudness (ebur128) | I = -15.7 LUFS, true peak **-1.4 dBFS** (≤ -1.0 dBFS), LRA 1.3 LU |
| Visual spot check | `out_en/ice_floats_qc_ai_bg.png` at 1.5 s shows the AI ice-cube frame, hedged "Density about 9% lower (USGS)", "about 9%" label, waterline arrow and two keyword caption lines. `out_en/ice_floats_qc_uncertainty.png` at 28.0 s shows the we-can-say / not-in-sources split and "Original paper: not checked" in the source line. `out_en/ice_floats_qc_final_card.png` at 35.5 s shows the restored ice-float/expansion visual with "Water expands". Smartphone safe-area check remains open. |
| Captions | `out_en/ice_floats.srt` carries the full narration for accessibility; burned-in captions stay two keyword lines per scene; the SRT is not uploaded as a visible track |

SHA-256 (if practical):

| File | SHA-256 |
| --- | --- |
| `out_en/ice_floats_fv.mp4` | `0b25b79b793df2d883d050b809a0433bebebcd75d5507e38d3bd5a94deb77234` |
| `assets/ai_ice_floats/ice_floats_clip.mp4` | `7c0664f8de18cea5fc11ff7d881762cb9aa0f5a7ade6ad14053495f84f4f7516` |
| `out_en/ice_floats_script.md` | `c518d8df70c19a725f4a8e42c2747a342afa9712cec2fa7e848868d7b1c7bcd8` |
| `out_en/ice_floats_description.md` | `d8ba87b14ad247df6fa986401780369c4a5b71eede9f16df39abb71482c493a9` |
| `out_en/ice_floats_disclosure.md` | `628c8d0d46e5db64fe91f2e6807c9a4fc8da70ab33bb33feaf93c934e2f2315b` |
| `build_ice_floats.py` | `a006aa120af7c144b76f138a371c6eb539c9e5eaffb1141fae4bba083db00410` |

## Review follow-up (2026-11-29)

- The fresh reviewer's question-mark hook suggestion is **rejected**: `SPEC.md` §3 and the strategy files require a contradiction opening with no question mark, and the assigned title has none.
- Kokoro read "USGS" as "usks" in scenes 1 and 4. Both narration lines now say "the United States Geological Survey"; source tables and on-screen source labels still say "USGS". Only those two scene WAVs were re-synthesised and fitted to their existing spans.
- The bare "-9%" overlay is gone: the heading sub-line is "Density about 9% lower (USGS)" and the caption is "Ice floats — about 9% less dense".
- The closing card no longer repeats the uncertainty panel; it shows the ice-float/expansion illustration. "Original paper: not checked" remains on the preceding uncertainty scene.
- The macro AI ice clip is retained as an accepted illustration, not as evidence for any number.

## Gate (2026-11-29)

- Fresh review of the final rebuilt file: `out_en/review_google_ice_floats.md` (verdict 修正必要). Findings adjudicated: keyword-only captions, organization-only source lines, the "Original paper: not checked" note and the no-question-mark hook are required by SPEC/SHORTS_STRATEGY; the macro AI ice background is an illustration, not a molecular claim. The USGS pronunciation, "about 9%" hedge and closing-visual mismatch were fixed before this review. No blocking change; upload permitted.
- Upload: done; private, scheduled 2026-12-21 21:30 JST, video ID `1o9XS-zc69E`.
- Synthetic-content declaration: audio yes (Kokoro af_heart), visuals AI-generated FreeVideo / MiniMax H3 background frames, music not synthetic (魔王魂).
- Studio declaration check: not performed; bsk is uninstalled. API sets `containsSyntheticMedia=True`; manual logged-in Chrome/CDP check would be required.
- Human gates before publishing: listen through the whole video and check smartphone safe area.
- Publication slot: 2026-12-21 21:30 JST.
API verification: `videos.list` returned `privacyStatus=private`, `publishAt=2026-12-21T12:30:00Z`, `uploadStatus=uploaded`. Studio declaration check not performed: bsk is uninstalled; a manual logged-in Chrome/CDP check would be required.
