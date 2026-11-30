# Polar water — build and verification record (2026-11-30)

## Result

- Title: **"Sea Water Freezes Below Zero #Shorts"** — suggested title used verbatim, no question mark.
- Intended slot: **2027-01-25 21:30 JST** (12:30 UTC). **Not uploaded or scheduled by this build.**
- File: `out_en/polar_water_fv.mp4`. Build: `build_polar_water.py`. Script: `out_en/polar_water_script.md`. Description / declaration drafts: `out_en/polar_water_description.md`, `out_en/polar_water_disclosure.md`. Accessibility SRT: `out_en/polar_water.srt`.
- Narration: 89 words, local Kokoro-82M `af_heart` (`en-us`, speed 0.98). Numbers spelled out for TTS; digits appear only in overlays and documents. Music: 魔王魂 "Piano 12" at 0.06 volume, not synthetic; no AI arrangement or training.
- Background: seven frames from one purpose-made AI-generated FreeVideo / MiniMax H3 clip in `assets/ai_polar_water/` (dark polar seawater beside floating ice). Heading/source cards, arrows, labels, the can-say split and two-line keyword captions are overlays. No vector artwork, hand-drawn scenery, photo, stock image or real footage is background. The clip is an illustration, not evidence for the claim.

## Sources opened directly with `read`

All three URLs were opened on 2026-11-30; every quotation below was confirmed in the page body. No URL failed. No polar air temperature or other number was invented. **We did not check the original paper.** No number was calculated by us.

| Organization | URL | Exact wording used | Claim | Primary / secondary |
| --- | --- | --- | --- | --- |
| NOAA Jetstream, "Sea Water" | https://www.noaa.gov/jetstream/ocean/sea-water | "The amount of salt in sea water determines the temperature at which sea water freezes because adding salt to water lowers the freezing temperature." / "Water with a salinity of 17ppt freezes at about 30°F (-1°C) and 35ppt water freezes at about 28.5°F (-2°C)." / "In sea water, there is typically close to 35 grams of dissolved salts in each liter (35ppt), but ranges between 33-37 grams per liter (33ppt - 37ppt)." | Opening number (about -2 °C at 35 ppt) and claim 1 (salt lowers the freezing temperature) | Primary for NOAA's own published wording; secondary for the physical claim (agency explainer, not the original paper). |
| National Snow and Ice Data Center (University of Colorado Boulder), "Science of Sea Ice" | https://nsidc.org/learn/parts-cryosphere/sea-ice/science-sea-ice | "Sea ice forms more slowly than freshwater ice for two main reasons. First, the freezing temperature of salt water is lower than freshwater; ocean temperatures must reach -1.8°C (28.8°F) to freeze." / "Fresh water freezes at 0°C (32°F), but the freezing point of seawater varies. For every 5 PSU increase in salinity, the freezing point decreases by 0.28°C (0.5°F); thus, in polar regions with an ocean salinity of about 32 PSU, the water begins to freeze at -1.8°C (28.8°F)." | Claim 2: the sourced polar value -1.8 °C at about 32 PSU | Primary for NSIDC's own published wording; secondary for the physical claim (data-center explainer, not the original paper). |
| NOAA National Ocean Service, "Can the ocean freeze?" | https://oceanservice.noaa.gov/facts/oceanfreeze.html | "Fresh water freezes at 32 degrees Fahrenheit but seawater freezes at about 28.4 degrees Fahrenheit, because of the salt in it." / "When seawater freezes, however, the ice contains very little salt because only the water part freezes." | Claim 3: sea ice holds very little salt because only the water freezes; corroboration of a sub-zero freezing point | Primary for NOAA's own published wording; secondary for the physical claim (agency explainer, not the original paper). |

The three pages give freezing points that differ slightly because salinity differs (about -2 °C at 35 ppt, -1.8 °C at about 32 PSU). The video does not present either number as valid for every polar location; that limit is stated in the final split scene.

## Structure

Six scenes. The opening puts the contradiction and the checked number in one sentence, with no preamble and no question mark: "Sea water stays liquid below zero. NOAA says salt lowers freezing to about minus two Celsius." At most three sourced claims: NOAA Jetstream (scenes 1–2), National Snow and Ice Data Center (scene 3), NOAA National Ocean Service (scene 4). Scene 5 separates **what we can say** (salt lowers freezing) from **what is not in the checked sources** (one number for all polar water) and carries "Original paper: not checked" in its source line. Scene 6 returns to the opening idea, states "We did not check the original paper.", and the closing card keeps **"Original paper: not checked"** in its sub-line through the spoken line. Burned-in captions are two keyword lines per scene; `out_en/polar_water.srt` carries the full narration for accessibility and is not uploaded as a visible subtitle track.

Ask Studio choices followed: unknown/inside type, contrast-first opening, 32–36 s (not the 25–28 s test), no-question-mark title, at most three sourced claims, final evidence-limit split, two-line keyword captions. The only recorded deviation is the fixed title carrying no number, so the checked number is in the opening sentence.

## AI background generation (one job, success)

- Prompt (exact, as recorded): "vertical 9:16 cinematic close-up of dark polar seawater at the edge of thin floating sea ice, cold deep blue water, soft overcast polar light, gentle ripples and small Ice fragments, calm still camera, no people, no animals, no text, no letters, no watermark, no logos, no buildings".
- Settings: one low-memory FreeVideo job, 320x576, 4.0 s, `quality='fastest'` (one pass, 4 steps), seed 20270125, prompt id `739d43f3-a249-4180-b989-339cfe8a65ed`. `freevideo.queue_state()` returned `(0, 0)` immediately before submission on the running ComfyUI server at `http://127.0.0.1:8189`.
- Result: `status=success`; output copied from `E:\FreeVideo\runtime\ComfyUI\output\FreeVideo\2026-11-30\dfe2bf759c704b75acc3b8ba74ebd070\video.mp4` to `assets/ai_polar_water/polar_water_clip.mp4`. No fallback was used; `generation_record.json` records `fallback: null`.
- Seven frames at 0.2, 0.7, 1.2, 1.7, 2.2, 2.7 and 3.2 s were extracted at 1080x1920 to `assets/ai_polar_water/bg1-7.png`; each scene uses a different frame. Visual check: dark open water at the edge of thin ice, cold overcast light, no people, animals, text artifacts or logos. FreeVideo code and MiniMax H3 weight licences are recorded in `SPEC.md` §5. The AI clip illustrates the setting; it is not evidence for any number.

## Build details

Final assembly command (one assembly after the audio preflight; no corrective rebuild):

```
PYTHONPATH=E:\yt-shorts-kit C:/Users/neoen/AppData/Local/Programs/Python/Python312/python.exe build_polar_water.py
```

- Voice: local Kokoro-82M `af_heart`, Apache 2.0, speed 0.98, synthesized scene by scene; 0.2 s gaps between scenes and a 1.0 s tail. Organizations are spelled out in narration; digits stay in captions and documents.
- Music: 魔王魂 "Piano 12" (`assets/bgm_maou/maou_bgm_piano12.mp3`) at 0.06 volume, mixed with narration and `loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.7:attack=5:release=50:level=0`.
- Fonts: Noto Sans JP Bold / Medium / Regular, installed on Windows.
- Assembly: ffmpeg image concat with per-scene durations measured from the audio; `scale=1080:1920,fps=24`; H.264 yuv420p; AAC 192 kbit/s. Scene starts measured from narration: 0, 6.460, 12.473, 19.349, 23.995 and 29.507 s; closing card at 31.307 s.
- Second hook (NSIDC polar value, scene 3) starts at 12.473 s, later than the ~10 s hypothesis in `ASK_STUDIO_STRATEGY.md`. This is a placement record, not a retention finding; the 16–24 h check is a parent/upload task.

## Verification

| Check | Result |
| --- | --- |
| `ffprobe` on `out_en/polar_water_fv.mp4` | Exit 0; `codec_name=h264`, `width=1080`, `height=1920`, `r_frame_rate=24/1`, `nb_frames=849`, container duration 35.400 s; AAC audio stream present |
| Full decode (`ffmpeg -v error -i out_en/polar_water_fv.mp4 -f null -`) | Exit 0, no decode errors |
| Length | 35.400 s container / 35.394 s narration — inside the 32–36 s Ask Studio target and SPEC's 30–45 s rule. Scene spans 6.460, 6.013, 6.875, 4.647, 5.511 and 5.887 s, all inside 3–9 s |
| Loudness (ebur128) | I = -16.4 LUFS, LRA 1.6 LU, true peak **-2.9 dBFS** (≤ -1.0 dBFS) |
| Narration timing | Scene starts in `out_en/polar_water_scene_starts.json`; SRT starts match to the ms (`out_en/polar_water.srt`) |
| Visual spot check | `out_en/polar_water_qc_open.png` (2 s), `_qc_polar.png` (14 s), `_qc_split.png` (26 s) and `_qc_final.png` (32.5 s) show different AI seawater/ice frames with heading/source cards, the 0 °C → about -2 °C arrow, the polar -1.8 °C panel, the can-say / not-in-sources split, the final card with "Original paper: not checked", and two keyword caption lines inside the desktop safe-area estimate. On-device smartphone check remains open. |
| Captions | Burned-in text stays two keyword lines per scene; the full-narration SRT is not uploaded as a visible subtitle track |

## SHA-256 records

| File | SHA-256 |
| --- | --- |
| `out_en/polar_water_fv.mp4` | `ca8252b5d46a230ef037d0d01289398d5f2c62c8a84f35002a57807dc73b6e47` |
| `build_polar_water.py` | `429b7b00c6218e5bf8925f0a0c0b14eec6ccb3a7b95506f16f9ef39dc9cc65df` |
| `out_en/polar_water_script.md` | `c4483c09439aaa44ba26a7f7131ddf3bff00f6c523ae66df426fd27a6183c960` |
| `out_en/polar_water_description.md` | `70ad55c742a7c178cadbe69e2034d2de6a7a8556b06f359f5c42e5a969ebe48a` |
| `out_en/polar_water_disclosure.md` | `b28e54edefbe529a0b460c96d7f8088b5f612c6031661d1c630e6b063243a567` |
| `out_en/polar_water.srt` | `c802966e3204e94d02bcd647452149b7814eddd574577f803c6f76d8c1707df0` |
| `out_en/polar_water_scene_starts.json` | `ebbd025a6854770b1064d7d9d31753f979a21892f14329cf4531a6415e0ac404` |
| `assets/ai_polar_water/polar_water_clip.mp4` | `84b08792ff70a1ff9c7e090335376afda66ce8c372186af9854cd4301fabd745` |
| `assets/ai_polar_water/generation_record.json` | `fbdf9bfac4f4372511c23a9f0fd3deb69d7e821c104f82d3cbe5f6cae02fee65` |
| `assets/ai_polar_water/bg1.png` | `c155f3d2c3a9106ca7da5f060155d9dc034d90f278de07e7970e2ebcb28f2d16` |
| `assets/ai_polar_water/bg4.png` | `4beda2feeb08fea31a31e7ee02dc0906310a95c30a7c9b626a29c8a7bc78aeaf` |
| `assets/ai_polar_water/bg7.png` | `f5d9762d2e67e59cdc33cf8349c3df739743b8339e2a8a55c57e6fa22e8fe2e4` |

## Gate (2026-11-30)

- Chat review of the final file: `out_en/review_chat_polar_water.md` — no blocking change; upload permitted. Reviewed from local contact sheet and source table; no Google AI upload.
- Built and machine-checked: 1080x1920, 24 fps, 35.4 s, full decode clean, true peak -2.9 dBFS.
- Upload: done; private, scheduled 2027-01-25 21:30 JST, video ID `d6x_LoShMPc`.
- Synthetic-content declaration: audio yes (Kokoro `af_heart`), visuals AI-generated FreeVideo / MiniMax H3 sea-ice frames, music not synthetic (魔王魂). API sets `containsSyntheticMedia=True`; Studio visual checks remain waived in this environment.
- Human gates before publishing: listen through the video and check the smartphone safe area. Record 16 h / 24 h metrics after publication; tag as unknown / inside explanation with contrast-first opening.
- Publication slot: 2027-01-25 21:30 JST.
API verification: `videos.list` returned `privacyStatus=private`, `publishAt=2027-01-25T12:30:00Z`, `uploadStatus=uploaded`.
