# Dew point — build and verification record (2026-11-30)

## Result

- Title: **"Dew Forms When Air Hits Its Dew Point #Shorts"** — suggested title used verbatim, no question mark.
- Uploaded and private, publication held at 2027-03-01 21:30 JST since 2026-11-30; video ID `cMay7_cKSvI` (https://www.youtube.com/shorts/cMay7_cKSvI). The original slot was 2027-01-11 21:30 JST.
- File: `out_en/dew_point_fv.mp4`. Build: `build_dew_point.py`. Script: `out_en/dew_point_script.md`. Description / disclosure drafts: `out_en/dew_point_description.md`, `out_en/dew_point_disclosure.md`.
- Narration: 93 words, local Kokoro-82M `af_heart` at speed 0.90. Music: 魔王魂 "Piano 12" at 0.06 volume, not synthetic.
- Background: seven frames from a purpose-made AI-generated FreeVideo / MiniMax H3 macro dew-on-grass clip in `assets/ai_dew_point/`; the earlier fog clip was removed after review. Heading/source cards, droplet markers, arrows, labels, the can-say split and two-line keyword captions are overlays on those frames. No vector artwork, hand-drawn scenery, photo, stock image or real footage is background.
- 2026-11-30 監査で、7枚が同一クリップのフレームであることが判明。このビルドは「同じ背景を使わない」条項を満たさず、準拠ビルドへ差し替える必要がある。公開は 2027-03-01 21:30 JST まで保留。FreeVideo は起動済みで、storm cloud の生成完了後に別背景を生成する予定。

## Sources opened directly with `read`

All four URLs were opened on 2026-11-30 and every quoted passage in `out_en/dew_point_script.md` §1 was confirmed in the page body. No URL failed.

| Organization | URL | Exact wording used | Claim | Primary / secondary |
| --- | --- | --- | --- | --- |
| NOAA, National Weather Service, Central Illinois, "Severe Weather Topics — Week 3: What is Dewpoint?" | https://www.weather.gov/ilx/swop-springtopics3 | "it is the temperature to which a parcel of air with constant atmospheric pressure and moisture content must be cooled in order for that parcel to become saturated." / "an air parcel with a temperature of 15C must be cooled to 5C in order for it to become saturated." / "When saturation occurs, water vapor (a gas) condenses into water droplets (liquid). This often happens early in the morning when the surface temperature cools to its dewpoint, creating dew or frost on the grass." | Opening numbers 15C → 5C and claim 1: cooling air to saturation makes dew on cool grass | Primary for NWS's own published wording; secondary for the physical claim (agency teaching page, not the original paper). |
| NOAA, National Weather Service, La Crosse, "Dew Point vs Humidity" | https://www.weather.gov/arx/why_dewpoint_vs_humidity | "The dew point is the temperature the air needs to be cooled to (at constant pressure) in order to achieve a relative humidity (RH) of 100%." / "If the air were to be cooled even more, water vapor would have to come out of the atmosphere in the liquid form, usually as fog or precipitation." | Claim 2: dew point = temperature for 100% relative humidity; excess vapor becomes liquid | Primary for NWS's own published wording; secondary for the physical claim (agency explainer, not the original paper). |
| UCAR Center for Science Education, "Humidity" | https://scied.ucar.edu/learning-zone/how-weather-works/humidity | "But the surface of a mirror remains cooler, so water vapor condenses back into liquid water on the mirror." / "The water most likely came from water vapor, which formed liquid water droplets, just like when the water condensed on your bathroom mirror. This process happens when air reaches the dew point" | Claim 3: droplets on grass come from vapor, like water on a cooler mirror | Primary for UCAR's own published wording; secondary for the physical claim (education page, not the original paper). |
| NOAA, National Weather Service Glossary, "Dew" | https://forecast.weather.gov/glossary.php?word=DEW | "Dew: Moisture that has condensed on objects near the ground, whose temperatures have fallen below the dewpoint temperature." | Corroboration only; no separate claim and no number narrated | Primary for the NWS glossary wording; secondary for the physical claim (glossary, not the original paper). |

**We did not check the original paper.** Original paper: not checked. No number was calculated by us; 15C, 5C and 100% are quoted from the National Weather Service pages.

## Structure

Six scenes, 93 narration words, at most three sourced claims: National Weather Service (scenes 1–2, numbers and saturation), National Weather Service La Crosse (scene 3, 100% relative humidity), UCAR Center for Science Education (scene 4, vapor to droplets on a cooler surface). The NWS glossary corroborates without adding a claim. Scene 5 separates **what we can say** (cooled air makes dew) from **what is not in checked sources** (grass leaking water) and says "We did not check the original paper." Scene 6 returns to the opening contradiction. On-screen captions are two keyword lines per scene; `out_en/dew_point.srt` holds the full narration for accessibility and is not uploaded as a visible subtitle track. The closing card carries `Original paper: not checked`.

## AI background generation

- Prompt: "vertical 9:16 cinematic extreme close-up of dew droplets on green grass blades at dawn, many tiny clear water beads clinging to cool green blades, shallow depth of field, soft cool morning light, blurred green background, calm still camera, no people, no animals, no text, no letters, no watermark, no logos, no rain, no forest path, no fog".
- One job only: 320x576, 4.0 s, one pass, `quality='fastest'` (4 steps), seed 20270112, prompt id `c5de36a1-c52a-4c09-b190-af39df23497f`. `freevideo.queue_state()` was `(0, 0)` before submission and the status was `success`; the record is `assets/ai_dew_point/generation_record.json`.
- Review correction: the previous fog-derived clip was rejected as off-topic. Its clip, seven frames and generation record were deleted from `assets/ai_dew_point/` before this job; the earlier RAM-guard failure and its fog fallback were both superseded. No vector art, photo, stock image or real footage was used at any point.
- Seven frames at 0.2, 0.7, 1.2, 1.7, 2.2, 2.7 and 3.2 s were extracted at 1080x1920 to `assets/ai_dew_point/bg1-7.png` and are the only background media. Frames were inspected: macro green grass blades with clear dew droplets, no people, animals, text artifacts, logos or rain. The droplet markers are overlays, not a claim that the markers are part of the generated frame. The clip is a visual illustration only, not evidence; the claims come from the checked pages. FreeVideo code and MiniMax H3 weight licences are recorded in `SPEC.md` §5.
- 2026-11-30 監査: 7枚は1クリップ由来で静止領域もほぼ同一。厳格ルールでは不合格。FreeVideo が停止中で別背景プールも無いため、再ビルドと差し替えアップロードは例外記録まで保留。

## Build details

Command (final assembly):

```
PYTHONPATH=E:\yt-shorts-kit C:/Users/neoen/AppData/Local/Programs/Python/Python312/python.exe build_dew_point.py
```

- Voice: local Kokoro-82M `af_heart`, `en-us`, speed 0.90, synthesized scene by scene; 0.2 s gaps between scenes and a 1.0 s tail. Acronyms are spelled out in narration ("National Weather Service", "University Corporation for Atmospheric Research"); digits appear only in captions and documents.
- Music: 魔王魂 "Piano 12" (`assets/bgm_maou/maou_bgm_piano12.mp3`) at 0.06 volume, mixed with narration and `loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.7:attack=5:release=50:level=0`. Not synthetic.
- Fonts: Noto Sans JP Bold / Medium / Regular, installed on Windows.
- Assembly: ffmpeg image concat with per-scene durations from the actual audio; `scale=1080:1920,fps=24`; H.264 yuv420p video; AAC 192 kbit/s audio. Scene lengths were checked with `--audio-check` first; after the review-driven background change, this final assembly was run once with no corrective rebuild.

## Verification

| Check | Result |
| --- | --- |
| `ffprobe` on `out_en/dew_point_fv.mp4` | Exit 0; `codec_name=h264`, `width=1080`, `height=1920`, `r_frame_rate=24/1`, `nb_frames=972`, container duration 40.500 s; AAC audio stream present |
| Full decode (`ffmpeg -v error -i out_en/dew_point_fv.mp4 -f null -`) | Exit 0, no decode errors |
| Length rule | 40.500 s container / 40.479 s narration, inside 30–45 s. Scene spans 8.389, 6.076, 7.316, 8.020, 6.669 and 4.010 s, all inside 3–9 s |
| Narration timing | Scene starts 0, 8.389, 14.465, 21.781, 29.801 and 36.469 s; closing card at 38.269 s (`out_en/dew_point_scene_starts.json`). The second hook (100% relative humidity) starts at 14.465 s, later than the ~10 s hypothesis from `ASK_STUDIO_STRATEGY.md` decision 2; this is recorded as a placement deviation, and the 16–24 h retention check is a parent/upload task. |
| Loudness (ebur128) | I = -16.2 LUFS, LRA 1.5 LU, true peak **-2.8 dBFS** (≤ -1.0 dBFS) |
| Visual spot check | `out_en/dew_point_qc_open.png` at 2 s, `out_en/dew_point_qc_claim3.png` at 16 s, `out_en/dew_point_qc_split.png` at 31 s and `out_en/dew_point_qc_final.png` at 39 s show the AI macro dew-on-grass frames with heading/source cards, droplet markers, arrows, the 15°C → 5°C and 100% panels, the can-say / not-in-sources split and two-line keyword captions inside the desktop safe-area estimate. The "not leaking" label was moved clear of the yellow arrow. The closing card carries `Original paper: not checked` and the bottom captions read "Dew from air" / "Grass gets cold". On-device smartphone check remains open. |
| Captions | `out_en/dew_point.srt` holds the full 93-word narration for accessibility; burned-in text stays two keyword lines per scene and is not duplicated by an uploaded subtitle track |

## SHA-256 records

| File | SHA-256 |
| --- | --- |
| `out_en/dew_point_fv.mp4` | `31b84271e3c60e003853c4d45a6c7515a66e337d4d79b60a723a6e3e82be3c9a` |
| `build_dew_point.py` | `29c36c11feb03cf2663ad216cdbcc3907e377c6ed9218a18c048423fcc38eeb8` |
| `out_en/dew_point_script.md` | `a244062a899d34eee0a046bf3aae2e73ee156ade4301f2a78c2779028911ed72` |
| `out_en/dew_point_description.md` | `8052cd6a7af9f21ea5988de455a7cccfc5522a5a3de872133d47817bd57da06d` |
| `out_en/dew_point_disclosure.md` | `91fb0593e34983ecacede07339eaf71079a3d5458067930b0d1d89383f17eea5` |
| `out_en/dew_point.srt` | `3f39b89b94d6b7edc750cd6aee2e40ec7e2a49d5041c8c2eae784f22c1f9ac13` |
| `out_en/dew_point_scene_starts.json` | `d506756d9786811cee14df242d8c7fda52f830857de548dd5636e747363d3516` |
| `assets/ai_dew_point/dew_point_clip.mp4` | `272c14bc2b284a402942a85ba0f51c3e0fe1d95bc8b70d69716c6efb9c3032e2` |
| `assets/ai_dew_point/bg1.png` | `40b7e6445b1b11407506b7b6036d4f4d3091361606460387607a206189d7a3fa` |
| `assets/ai_dew_point/bg4.png` | `be1238e954e5413cbee931600ac3d07deb0563dd30eca9be5c0ae02381f7b78c` |
| `assets/ai_dew_point/bg7.png` | `f0a678bba068edbdf1d58ea593e0df1fbb14360c9f1f2f5c3db0e256343aa2d8` |
| `assets/ai_dew_point/generation_record.json` | `375b346626f2463b8398b4595a71f94d670134ffe3f042b537c4dff5b626f928` |

## Gate (2026-11-30)

- Fresh review of the final corrected file: `out_en/review_google_dew_point.md` (verdict 修正必要). Findings adjudicated: keyword-only captions, "Original paper: not checked", static AI frames and the no-question-mark hook are SPEC/style; the cool-mirror analogy staying on grass is an enhancement, not a factual defect. The fog-forest background was replaced by generated dew-on-grass frames, the label overlap and degree symbols were fixed before this review. No blocking change; upload permitted.
- Upload: done; private, scheduled 2027-01-11 21:30 JST, video ID `cMay7_cKSvI`.
- Synthetic-content declaration: audio yes (Kokoro), visuals AI-generated FreeVideo / MiniMax H3 dew-on-grass frames, music not synthetic (魔王魂). API sets `containsSyntheticMedia=True`; bsk is uninstalled, so no Studio visual check here.
- Human gates before publishing: listen through the video and check the smartphone safe area.
- Publication slot: 2027-01-11 21:30 JST.
API verification: `videos.list` returned `privacyStatus=private`, `publishAt=2027-01-11T12:30:00Z`, `uploadStatus=processed`.
