# Sound in water — build and verification record (2026-11-30)

## Result

- Title: **"Sound Travels Faster in Water #Shorts"** — suggested title used verbatim, no question mark.
- Target publication slot: 2027-01-13 21:30 JST. Final build awaiting parent review; **not uploaded, not scheduled, not committed**.
- File: `out_en/sound_in_water_fv.mp4`. Build: `build_sound_in_water.py`. Script: `out_en/sound_in_water_script.md`. Description / disclosure drafts: `out_en/sound_in_water_description.md`, `out_en/sound_in_water_disclosure.md`. Accessibility SRT: `out_en/sound_in_water.srt`.
- Narration: 100 words, local Kokoro-82M `af_heart` (`en-us`, speed 0.96). Numbers spelled out for TTS; digits appear only in captions and documents. Music: 魔王魂 "Piano 12" at 0.06 volume, not synthetic.
- Background: seven frames from an **already checked AI-generated** FreeVideo / MiniMax H3 underwater clip (deep blue water, light shafts from the surface), reused after the clip generated for this episode failed on the RAM guard. Heading/source cards, speed arrows, labels, the can-say split and two-line keyword captions are overlays on those frames. No vector artwork, hand-drawn scenery, photo, stock image or real footage is background.

## Sources opened directly with `read`

All three URLs were opened on 2026-11-30 and every quoted passage in `out_en/sound_in_water_script.md` §1 was confirmed in the page body. No URL failed.

| Organization | URL | Exact wording used | Claim | Primary / secondary |
| --- | --- | --- | --- | --- |
| NOAA National Ocean Service, "How far does sound travel in the ocean?" | https://oceanservice.noaa.gov/facts/sound.html | "While sound moves at a much faster speed in the water than in air, the distance that sound waves travel is primarily dependent upon ocean temperature and pressure." / "The channeling of sound waves allows sound to travel thousands of miles without the signal losing considerable energy." | Scene 3: sound moves much faster in water; channeling carries waves thousands of miles | Primary for NOAA's own published wording; secondary for the physical claim (explainer, not the original paper). |
| University of California, Los Angeles, Physics 5B, David Bauer, "Sound Waves" | https://dbauer.physics.ucla.edu/5b/20-sound-waves/ | "Water is about 800 times as dense as air, but it is far harder to compress. As a result, sound travels about four times as fast in water as in air." Table: "Air (20°C) 343 m/s", "Water (20°C) 1480 m/s". | Opening "about four times" and scene 2 speeds | Primary university lecture notes; secondary for the physical claim (teaching notes, not the original paper). |
| Boston University, Physics 211, "Sound Waves" | http://physics.bu.edu/~redner/211-sp06/class-oscillations/class18_sound.html | "The bulk modulus is a measure of how incompressible a material is. The higher the value, the less its volume changes when the pressure changes. Gases generally have small values of B, liquids have higher values, and solids even higher." Table: "Air (0 degrees C) 331", "Air (20 degrees C) 343", "Water 1402" m/s. | Scene 4: liquids have higher bulk modulus and resist compression | Primary university class page; secondary for the physical claim (class notes, not the original paper). |

**We did not check the original paper.** Original paper: not checked. No number was calculated by us: "about four times", 1480 m/s, 343 m/s and "thousands of miles" come from the checked pages. All numbers are tied to the stated conditions; the video does not give one speed for all depths.

## Structure

Six scenes. Opening states the contradiction and the checked number in the same first sentence, with no preamble: "Sound is faster in water, not slower; a University of California page says about four times that of air." At most three sourced claims: UCLA Physics 5B (scenes 1–2), NOAA Ocean Service (scene 3), Boston University Physics (scene 4). Scene 5 is a transition. Scene 6 separates **what we can say** (water is faster) from **what is not in checked sources** (one fixed speed for all depths) and says "We did not check the original paper." `Original paper: not checked` stays in the scene-6 heading sub-line and the closing-card sub-line through the spoken line; the card starts at 35.238 s and runs to the end. Affirmative keyword captions replaced the earlier negative wording: scene 1 "Water: ~4x faster" / "Air: slower", scene 5 "Water is faster" / "Air: slower"; no question mark. Burned-in captions are two keyword-only lines per scene; `out_en/sound_in_water.srt` carries the full narration for accessibility and is not uploaded as a visible subtitle track.

## AI background generation (one attempt, failed; checked clip reused)

- Requested prompt: "vertical 9:16 cinematic underwater scene, clear deep blue water, soft shafts of light from the surface, gentle drifting particles and very faint concentric ripple rings in the water, calm still camera, no fish, no people, no text, no letters, no watermark, no logos, no buildings".
- Settings: one low-memory FreeVideo job, 320x576, 4.0 s, `quality='fastest'` (one pass, 4 steps), seed 20261201, prompt id `1abb0009-6984-47e0-81e6-bb312409a000`. `freevideo.queue_state()` returned `(0, 0)` immediately before submission.
- Result: `status=error`, `outputs={}`. ComfyUI reported `RuntimeError` at `FreeVideoGenerate` / `encoder_compute`: "MemoryError: RAM guard: system_or_commit_pressure. Working RAM 1.73 GiB / budget 9.88 GiB; available physical/commit headroom 0.12 GiB / emergency floor 0.250 GiB. Physical RAM available 1.09 GiB; Windows commit headroom 0.125 GiB."
- **Deviation (recorded as required):** no second generation was attempted under the one-job rule. The checked, already AI-generated FreeVideo / MiniMax H3 underwater clip `assets/ocean2500/deep/clip1.mp4` (used and verified in the earlier deep-sea build) was copied to `assets/ai_sound_in_water/sound_in_water_reused_clip.mp4`. Seven frames at 0.2, 0.7, 1.2, 1.7, 2.2, 2.7 and 3.2 s were extracted at 1080x1920 to `assets/ai_sound_in_water/bg1-7.png`; each scene uses a different frame. Visual check: deep blue water, surface light shafts, no fish, people, text or logos. No vector art was substituted. Licences for FreeVideo code and MiniMax H3 weights are recorded in `SPEC.md` §5. The AI clip is a visual illustration only, not evidence for the claim; the claims come from the checked pages.

## Build details

Final assembly command (text-only overlay fixes applied, then assembled once; no audio or source-claim change):

```
PYTHONPATH=E:\yt-shorts-kit C:/Users/neoen/AppData/Local/Programs/Python/Python312/python.exe build_sound_in_water.py
```

- Voice: local Kokoro-82M `af_heart`, Apache 2.0, speed 0.96, synthesized scene by scene; 0.2 s gaps between scenes and a 1.0 s tail. Kokoro model and voice files are in `assets/tts/kokoro/`.
- Music: 魔王魂 "Piano 12" (`assets/bgm_maou/maou_bgm_piano12.mp3`) at 0.06 volume, mixed with narration and `loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.7:attack=5:release=50:level=0`. Not synthetic; no AI arrangement or training.
- Fonts: Noto Sans JP Bold / Medium / Regular, installed on Windows.
- Assembly: ffmpeg image concat with per-scene durations from the actual audio; `scale=1080:1920,fps=24`; H.264 yuv420p video; AAC 192 kbit/s audio. One overlay-only preflight image check was done before assembly; the final MP4 was encoded once after the text-only fixes.
- Scene starts measured from narration: 0, 7.401, 13.736, 20.004, 27.371 and 30.485 s. The second hook (scene 2, speed table) starts at 7.401 s, near the ~10 s hypothesis; the 16–24 h retention check remains a parent/upload task. The closing card starts at 35.238 s.

## Verification

| Check | Result |
| --- | --- |
| `ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames -show_entries format=duration` | Exit 0; `codec_name=h264`, `width=1080`, `height=1920`, `r_frame_rate=24/1`, `nb_frames=919`, container duration 38.300 s (audio AAC, 3586 frames) |
| Full decode (`ffmpeg -v error -i out_en/sound_in_water_fv.mp4 -f null -`) | Exit 0, no decode errors |
| Length rule | 38.300 s container / 38.238 s narration, inside 30–45 s. Scene spans 7.401, 6.335, 6.268, 7.367, 3.113 and 7.753 s, all inside 3–9 s |
| Loudness (ebur128) | I = -16.2 LUFS, LRA 1.6 LU, true peak **-2.9 dBFS** (≤ -1.0 dBFS) |
| Narration timing | Scene starts in `out_en/sound_in_water_scene_starts.json`; SRT starts match to the ms (`out_en/sound_in_water.srt`) |
| Visual spot check | `out_en/sound_in_water_qc_2.png`, `_qc_15.png`, `_qc_32.png` and `_qc_37.png` show different AI underwater frames with source/heading cards, speed arrows, labels, the can-say split, two-line affirmative keyword captions and `Original paper: not checked` retained on the heading and final card through the spoken line, inside the desktop safe-area estimate. On-device smartphone check remains open. |
| Captions | Burned-in text stays two keyword lines per scene; the full-narration SRT is not uploaded as a visible subtitle track |

## SHA-256 records

| File | SHA-256 |
| --- | --- |
| `out_en/sound_in_water_fv.mp4` | `9a352cf725516bbe900e655a6a0ccedd9e30d4533978f1dfd8c61a23402ea1b5` |
| `build_sound_in_water.py` | `b85aed21f56afac299df3e0d3277a0e5df159a9516e23ff3e1053e33779ed076` |
| `out_en/sound_in_water_script.md` | `a5058f35b439ae30184c03dcc9b9f88ebda14931066912491f30604529d9c23f` |
| `out_en/sound_in_water_description.md` | `179334354815c30dc57a3c74da1e5aacd41f45ed286d9ecf5f279d528310efe4` |
| `out_en/sound_in_water_disclosure.md` | `05ea37d63dc536d12c493ef8a3a2804bbe7ef3369265a96c7127bb8bb6e4e460` |
| `out_en/sound_in_water.srt` | `494853cf33cff404fd434c810f10767517cc9d38704f10cd09ea49bd6f94ed6c` |
| `out_en/sound_in_water_scene_starts.json` | `0af503aa675faca111efe4bfb483d4db8058cee3f60169ef0aad24ff0b8e20f4` |
| `assets/ai_sound_in_water/sound_in_water_reused_clip.mp4` | `80881158955a2fca0e75d04fac6078cdc25edd5c6073899d992f0a06f7bbf9fe` |
| `assets/ai_sound_in_water/bg1.png` | `288c18a3fe64118244287f26a1b4b25ea7d2d3ce27b422932b2a77093cfabfad` |
| `assets/ai_sound_in_water/bg4.png` | `0608a1a045a0b6fb2340e8527964b0c6884fe57ad8136ad58ee4ce3cecd1257f` |
| `assets/ai_sound_in_water/bg7.png` | `be851c38e523184378151b4e9f3a4f84e71cb8fb0434e50b2ce4c3abdaaca734` |

## Gate (2026-11-30)

- Fresh review of the final corrected file: `out_en/review_google_sound_in_water.md` (verdict 修正必要). Findings adjudicated: keyword-only captions, "Original paper: not checked", static AI frames and the no-question-mark hook are SPEC/style; UI overlap is a real-device check. The unclear negative captions, missing degree symbol and disclosure timing were fixed before this review. No blocking change; upload permitted.
- Upload: done; private, scheduled 2027-01-13 21:30 JST, video ID `3lhMT4G0qss`.
- Synthetic-content declaration: audio yes (Kokoro `af_heart`), visuals AI-generated FreeVideo / MiniMax H3 underwater frames, music not synthetic (魔王魂). API sets `containsSyntheticMedia=True`; bsk is uninstalled, so no Studio visual check here.
- Human gates before publishing: listen through the video and check the smartphone safe area. Record 16–24 h metrics after publication.
- Publication slot: 2027-01-13 21:30 JST.
API verification: `videos.list` returned `privacyStatus=private`, `publishAt=2027-01-13T12:30:00Z`, `uploadStatus=uploaded`.
