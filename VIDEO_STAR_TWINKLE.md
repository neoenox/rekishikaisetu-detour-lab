# Star twinkle — build and verification record (2026-11-29)

## Result

- Title: **"Stars Twinkle Because Air Moves #Shorts"** — suggested title used verbatim, no question mark.
- Target publication slot: 2027-01-06 21:30 JST. Final build reviewed by parent; upload pending.
- File: `out_en/star_twinkle_fv.mp4`. Build: `build_star_twinkle.py`. Script: `out_en/star_twinkle_script.md`. Description / disclosure drafts: `out_en/star_twinkle_description.md`, `out_en/star_twinkle_disclosure.md`.
- Narration: 95 words, local Kokoro-82M `af_heart` (scenes 2–6 at speed 0.88; the re-synthesized opening at 0.96, fitted to its original span). Music: 魔王魂 "Piano 12" at 0.06 volume, not synthetic.
- Background: seven frames from a purpose-made AI-generated FreeVideo / MiniMax H3 star-field clip (point-like stars, no Moon, people or text). Heading/source cards, small star markers, arrows, hot/cold labels, the can-say split and two-line keyword captions are overlays on those frames. No vector artwork, hand-drawn scenery, photo, stock image or real footage is background.

## Sources opened directly with `read`

All four URLs were opened on 2026-11-29 and every quoted passage in `out_en/star_twinkle_script.md` §1 was confirmed in the page body. No URL failed.

| Organization | URL | Exact wording used | Claim | Primary / secondary |
| --- | --- | --- | --- | --- |
| University of Virginia, Department of Astronomy, ASTR 5110 lecture notes, "Observing Through Earth's Atmosphere: Turbulence and Seeing" | https://srmastro.uvacreate.virginia.edu/astr511/lectures/atmos1/turbulence.html | "Wind and convection and other currents create turbulence, which mixes layers with differing indices of refraction in non-uniform and constantly changing ways. The net result has a serious effect (e.g., tilting, bending and corrugating) on transiting, initially plane-parallel wavefronts." / "This is the source of the 'twinkling' phenomenon we are familiar with." / "for 500 nm light, *n = 1.0003* at sea level and *n = 1.0001* at 10 km altitude." | Opening number 1.0003 and claim 1: turbulent air bends the light path | Primary for the department's own lecture wording; secondary for the physical claim (teaching notes, not the original paper). |
| NASA, APOD, "Firing Lasers to Tame the Sky" (2021-02-10) | https://science.nasa.gov/image-article/apod-2021-february-10-firing-lasers-to-tame-the-sky | "Why do stars twinkle? Our atmosphere is to blame as pockets of slightly off-temperature air, in constant motion, distort the light paths from distant astronomical objects. Atmospheric turbulence is a problem for astronomers because it blurs the images of the sources they want to study." | Claim 2: moving pockets of off-temperature air distort the light path | Primary for NASA's own published wording; secondary for the physical claim (APOD explainer, not the original paper). |
| Optical Society of America / Florida State University, "Why do the Stars Twinkle?" | https://osa.magnet.fsu.edu/tutorials/starstwinkle.html | "Because Earth's atmosphere is in constant motion, with pockets of hot and cold air moving around constantly, the path of light rays from a distant star are constantly being changed." / "For example, light rays bend differently in cold air and hot air. The continual motion of hot and cold air pockets in our naturally turbulent atmosphere causes the light rays from a star to move continuously. In addition to this constant jitter in the apparent position of a star, the turbulent pockets of moving air also focus and defocus the starlight, making it appear to randomly change its brightness." / "If you travel outside the atmosphere and view the same stars from a space ship, you will not see twinkling. Instead, the stars will just shine steadily through the calm of space." | Claim 3 and scene 4: different bending in hot/cold air shifts path and brightness; steady starlight above the air | Primary for the tutorial's own published wording; secondary for the physical claim (university-hosted education page, not the original paper). |
| NASA, APOD, "Why Stars Twinkle" (2000-07-25) | https://science.nasa.gov/image-article/apod-2000-july-25-why-stars-twinkle | "The Earth's atmosphere, however, is clumpy, so that different air pockets produce different images of a single point-like star. Because the atmosphere is always windy and changing, the number and position of images is always changing, with the result that stars appear to twinkle." | Corroboration only; no separate claim and no number narrated | Primary for NASA's own published wording; secondary for the physical claim (APOD explainer, not the original paper). |

**We did not check the original paper.** Original paper: not checked. No number was calculated by us; 1.0003 is quoted from the University of Virginia notes for 500 nm light, with the wavelength omitted in the spoken line for plain English.

## Structure

Six scenes, 95 narration words, at most three sourced claims: University of Virginia (scene 1, number and bending), NASA APOD 2021 (scene 2, moving pockets of air), Florida State University / OSA (scene 3 and its scene-4 space corollary). The 2000 NASA APOD page corroborates without adding a claim. Scene 5 separates **what we can say** (air bends light) from **what is not in checked sources** (a star changing its own light) and says "We did not check the original paper." Scene 6 returns to the opening contradiction. On-screen captions are two keyword lines per scene; `out_en/star_twinkle.srt` holds the full narration for accessibility and is not uploaded as a visible subtitle track. The final card carries `Original paper: not checked`.

## AI background generation (three attempts, one success)

- Prompt: "vertical 9:16 cinematic star field, many small sharp point-like stars scattered across a deep blue-black night sky, faint milky way haze, subtle gentle twinkling, calm still camera, no Moon, no planet, no horizon, no people, no text, no letters, no watermark, no logos, no buildings".
- Attempt 1: 384x704, 6.0 s, `quality='fast'` (one pass, 6 steps), seed 20261129, prompt id `ef500266-74c2-4d5e-9031-fb45068217aa`. Queue `(0, 0)` before submission. Failed at `encoder_compute`: "MemoryError: RAM guard: system_or_commit_pressure. Working RAM 1.73 GiB / budget 9.66 GiB; available physical/commit headroom 0.22 GiB / emergency floor 0.250 GiB. Physical RAM available 4.11 GiB; Windows commit headroom 0.218 GiB." Outputs `{}`, status `error`.
- Attempt 2: 384x704, 6.0 s, `quality='fastest'` (4 steps), prompt id `513c1145-9bc8-4aed-8647-bdbb9b59e862`. Queue `(0, 0)` before submission. Failed at the same stage: commit headroom 0.202 GiB against the 0.250 GiB floor; outputs `{}`, status `error`.
- Attempt 3 (used): the smallest profile, 320x576, 4.0 s, `quality='fastest'` (4 steps), seed 20261131, prompt id `bc6e0e4c-6397-4d2a-8d62-331aa9aa8ef1`. Queue `(0, 0)` before submission; status `success`. The clip was copied to `assets/ai_star_twinkle/star_twinkle_clip.mp4`; seven frames at 0.2, 0.7, 1.2, 1.7, 2.2, 2.7 and 3.2 s were extracted at 1080x1920 to `assets/ai_star_twinkle/bg1-7.png` and are the only background media. Visual check: dense point-like stars and Milky Way haze, no Moon, people, text or logos.
- The earlier Moon clip was deleted from `assets/ai_star_twinkle/` and is not used. Licences for FreeVideo code and MiniMax H3 weights are recorded in `SPEC.md` §5. The AI clip is a visual illustration only, not evidence for the claim; the claims come from the checked pages.

## Build details

Command (final assembly; one overlay-only corrective pass after QC):

```
PYTHONPATH=E:\yt-shorts-kit C:/Users/neoen/AppData/Local/Programs/Python/Python312/python.exe build_star_twinkle.py
```

- Voice: local Kokoro-82M `af_heart`, `en-us`, scenes 2–6 at speed 0.88, synthesized scene by scene; 0.2 s gaps between scenes and a 1.0 s tail. After review the opening line was reworded to "The star itself does not flicker; …", re-synthesized only for scene 1 at speed 0.96, leading/trailing silence trimmed and padded back to the original 8.394667 s span, so the scene starts did not change. The refractive-index value is spelled out for TTS ("one point zero zero zero three"); digits appear only in captions and documents.
- Music: 魔王魂 "Piano 12" (`assets/bgm_maou/maou_bgm_piano12.mp3`) at 0.06 volume, mixed with narration and `loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.7:attack=5:release=50:level=0`. Not synthetic.
- Fonts: Noto Sans JP Bold / Medium / Regular, installed on Windows.
- Assembly: ffmpeg image concat with per-scene durations from the actual audio; `scale=1080:1920,fps=24`; H.264 yuv420p video; AAC 192 kbit/s audio.
- A pre-flight assembly was rejected by the built-in check because the earlier opening ran 9.62 s (outside the 3–9 s scene rule); that line was tightened and rebuilt. After review, the opening overclaim was changed to "The star itself does not flicker", scene 1 alone was re-synthesized and fitted to its original span, and the two failed generation attempts were followed by a successful star-field clip that replaced every background frame. The Moon clip and its copies were deleted. One overlay-only corrective assembly earlier moved star markers off the Moon; the final overlay positions were retained with the new star-field background. The final assembly was run once after all inputs were ready.

## Verification

| Check | Result |
| --- | --- |
| `ffprobe` on `out_en/star_twinkle_fv.mp4` | Exit 0; `codec_name=h264`, `width=1080`, `height=1920`, `r_frame_rate=24/1`, `nb_frames=1020`, container duration 42.500 s |
| Full decode (`ffmpeg -v error -i out_en/star_twinkle_fv.mp4 -f null -`) | Exit 0, no decode errors |
| Length rule | 42.5 s container / 42.479 s narration, inside 30–45 s. Scene spans 8.59, 7.98, 8.84, 4.99, 7.52 and 4.56 s, all inside 3–9 s |
| Narration timing | Scene starts 0, 8.595, 16.571, 25.410, 30.402 and 37.921 s; closing card at 39.721 s (`out_en/star_twinkle_scene_starts.json`). Second hook at 8.595 s, near the ~10 s hypothesis; the 16–24 h retention check is a parent/upload task. |
| Loudness (ebur128) | I = -16.3 LUFS, LRA 1.9 LU, true peak **-3.0 dBFS** (≤ -1.0 dBFS) |
| Visual spot check | `out_en/star_twinkle_qc_open.png` at 2 s, `out_en/star_twinkle_qc_claim3.png` at 18 s, `out_en/star_twinkle_qc_split.png` at 31 s and `out_en/star_twinkle_qc_final.png` at 41 s show AI star-field frames (point-like stars, no Moon, people or text) with star markers, heading/source cards, hot/cold panels, can-say / not-in-sources split and two-line keyword captions inside the desktop safe-area estimate. The final card carries `Original paper: not checked` and the bottom caption reads "Air moves" / "Stars seem to flicker". On-device smartphone check remains open. |
| Captions | `out_en/star_twinkle.srt` holds the full 95-word narration for accessibility; burned-in text stays two keyword lines per scene and is not duplicated by an uploaded subtitle track |

## SHA-256 records

| File | SHA-256 |
| `out_en/star_twinkle_fv.mp4` | `8a6e68b9e0c889c02c3064647007818540a09dcf6a5be4bb65922f53567c69d4` |
| `build_star_twinkle.py` | `c208953613fd7af850e4c155137496d8f23eb11e9ab4dfb7a6c84c006b5ce291` |
| `out_en/star_twinkle_script.md` | `5a6920150d39eacacc3bfc6b5a5c3732289883b18fee28c6fa96a20a6009a35f` |
| `out_en/star_twinkle_description.md` | `dd84423878e2d273ff5a4ecda18d75f95c5d01f753912c79b2ee4ffab2178ec3` |
| `out_en/star_twinkle_disclosure.md` | `6bb40a8470089570298a08439a78264263da53daec5bb3b1a5a95d275d243fb3` |
| `out_en/star_twinkle.srt` | `bbdf06c1e681f45b8dae9f0cb67b76f817772084138c9a18520347024ef83e46` |
| `out_en/star_twinkle_scene_starts.json` | `6435583edcfc9e4e54c39655ac337aa3291e6615e7e0dfca474106598f100cec` |
| `assets/ai_star_twinkle/star_twinkle_clip.mp4` | `6c32cb471b396699d94e6746eddaed2b279b2402b5cc994fa438f50d7e0391d9` |
| `assets/ai_star_twinkle/bg1.png` | `8ce86bfb03e1a0c5962e1a96a954cc9d46cf6340a14ea590d1c36972d3ed8771` |
| `assets/ai_star_twinkle/bg4.png` | `354eb113ed43f9b5f2cf8a8b02be491727b028ba0d43114606c39e6e94111683` |
| `assets/ai_star_twinkle/bg7.png` | `72ab86073242a45f09105d6fe2af06877aa375c8ee4d1b587be248cef1f85d35` |

## Gate (2026-11-29)

- Fresh review of the final corrected file: `out_en/review_google_star_twinkle.md` (verdict 修正必要). Findings adjudicated: keyword-only captions, "Original paper: not checked", static AI star-field background and the no-question-mark hook are SPEC/style; UI overlap is a real-device check. The Moon background and the overclaiming opening were fixed before this review; the background/theme section is now clean. No blocking change; upload permitted.
- Upload: done; private, scheduled 2027-01-06 21:30 JST, video ID `8OqtB65xKQI`.
- Synthetic-content declaration: audio yes (Kokoro `af_heart`), visuals AI-generated FreeVideo / MiniMax H3 star-field frames, music not synthetic (魔王魂). API sets `containsSyntheticMedia=True`; bsk is uninstalled, so no Studio visual check here.
- Human gates before publishing: listen through the video and check the smartphone safe area.
- Publication slot: 2027-01-06 21:30 JST.
API verification: `videos.list` returned `privacyStatus=private`, `publishAt=2027-01-06T12:30:00Z`, `uploadStatus=processed`.
