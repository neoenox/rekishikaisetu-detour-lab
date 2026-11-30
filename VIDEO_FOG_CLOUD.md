# Fog cloud — build and verification record (2026-11-29)

## Result

- Working title: **"Fog Is a Cloud You Can Walk Through #Shorts"** (no question mark). Uploaded and private, scheduled for the 2027-01-01 21:30 JST slot; video ID `FLRw2FsLUmA`.
- File: `out_en/fog_cloud_fv.mp4`. Build: `build_fog_cloud.py`. Script: `out_en/fog_cloud_script.md`. Description / disclosure drafts: `out_en/fog_cloud_description.md`, `out_en/fog_cloud_disclosure.md`.
- Narration: 87 words, local Kokoro-82M `af_heart` at speed 0.88. Music: 魔王魂 "Piano 12" at 0.06 volume, not synthetic.
- Background: seven frames extracted from one purpose-made AI fog clip generated with FreeVideo (MiniMax H3) in `assets/ai_fog_cloud/fv_clip.mp4`. Heading/source cards, arrows, label dots, can-say / cannot-say panels and two-line keyword captions are overlays on those frames. No vector artwork, photo, stock image or real footage is background.

## Sources opened directly with `read`

| Organization | URL | Exact wording used | Claim | Primary / secondary |
| --- | --- | --- | --- | --- |
| NOAA NESDIS, "What's the Difference Between Fog and Clouds?" (2 Sep 2025) | https://www.nesdis.noaa.gov/about/k-12-education/atmosphere/whats-the-difference-between-fog-and-clouds | "Clouds and fog both form when water vapor condenses or freezes to form tiny droplets or crystals in the air, but clouds can form at many different altitudes while fog only forms near the ground." / "Fog is a kind of cloud that touches the ground." | Fog is a kind of cloud touching the ground | Primary as a first-party official NOAA page; secondary as research evidence (education page, not a paper) |
| NOAA / National Weather Service, JetStream, "Types of Weather Phenomena" | https://www.noaa.gov/jetstream/synoptic/types-of-weather-phenomena | "Visible minute water particles (droplets) at the Earth's surface that reduce horizontal visibility to less than 5/8th mile (1 km). Unlike drizzle, fog does not fall to the ground but remains suspended." | Opening number (under 1 km) and non-falling suspended droplets | Primary as an official first-party NOAA/NWS page; secondary as research evidence |
| NOAA / National Weather Service, JetStream, "Weather Glossary: F's", "Fog (FG)" | https://www.noaa.gov/jetstream/appendix/weather-glossary-f | "A visible aggregate of minute water particle (droplets) which are based at the Earth's surface and reduces horizontal visibility to less than 5/8 statue mile (1 km), and unlike drizzle, it does not fall to the ground." | Corroborates the ground-based definition and 1 km figure | Primary as an official first-party NOAA/NWS glossary; secondary as research evidence |
| NASA Earthdata, "Fog" | https://www.earthdata.nasa.gov/topics/atmosphere/fog | "The ground-level clouds of tiny water droplets known as fog are all at once beautiful, mysterious, hazardous, and beneficial." | Ground-level clouds of tiny droplets | Primary as an official first-party NASA page; secondary as research evidence |

All four pages were opened on 2026-11-29 and their wording confirmed in the page body. **We did not check the original paper.** None of these pages is a primary research paper. An attempt to open `https://www.weather.gov/jetstream/fog` landed on the JetStream landing page, and `https://scied.ucar.edu/learning-zone/clouds/fog` returned 404; neither is cited. No browser backend was substituted for `read`.

At most three sourced claims are used, one per sourced body scene (NOAA NESDIS, NASA Earthdata, NOAA/NWS). The single spoken number, under one kilometre, is quoted from the checked NOAA/NWS pages; it is not our calculation.

## AI background generation

- First generation attempt: FreeVideo (FlashML-org) / MiniMax H3 local ComfyUI at `http://127.0.0.1:8188`; prompt id `15ad1e0d-5348-4619-969d-91c73cdedeff`, fog-forest prompt, 384x704, 6.0 s, `quality='fast'`, `base_steps=6`, seed `20261229`. The shared queue was `(1 running, 1 pending)` and `GET /history/<prompt id>` returned `{}`, so that job never started; the waiting client was cancelled and no storm-cloud reuse was kept.
- Successful generation after parent instruction: same prompt and low-memory settings, queue `(0,0)`, prompt id **`7515d5a7-ff27-4af9-9e13-1cc2a130e73f`**, clip copied to `assets/ai_fog_cloud/fv_clip.mp4`. Prompt: "Vertical 9:16 cinematic view along a quiet forest path on a cool morning, thick soft white fog hugging the ground between tall trees, low cloud layer sitting at ground level, visibility fading into pale grey in the distance, damp grass, soft diffused daylight, calm still air, no people, no animals, no text, no logos, no rain, no smoke".
- Seven frames at 0.3, 1.1, 1.9, 2.7, 3.5, 4.3 and 5.1 s were extracted at 1080x1920 into `assets/ai_fog_cloud/bg1-7.png` and used across six scenes plus the closing card. The frames show fog/ground-level mist among trees, not high storm cloud.
- Licences for FreeVideo and MiniMax H3 are recorded in `SPEC.md` §5.

## Build details

- Audio: 38.208 s total, unchanged scene starts 0.0, 6.359, 12.331, 18.428, 25.061, 30.530 s. After review, only scene 2 was re-synthesised with "NOAA's satellite service says…" instead of the mispronounced acronym; leading silent samples were trimmed from scenes 1 and 2 and both were padded back to their original spans. First audible sample in the encoded audio is at 0.005 s. The second hook in scene 3 starts at 12.33 s (a hypothesis near the 10 s marker, not a validated retention result). Closing card begins at 32.530 s.
- One rebuild after the review fixes: Kokoro scene WAVs (only scene 2 re-synthesised, scenes 1/2 de-silenced and fitted) -> concatenated narration WAV -> SRT -> seven 1080x1920 overlay PNGs -> ffmpeg concat + 魔王魂 mix with `loudnorm=I=-14:TP=-1.5:LRA=11` and `alimiter=limit=0.7:attack=5:release=50:level=0`.
- Caption limit: two keyword lines per scene; the full narration SRT is for accessibility only and is not uploaded as a visible subtitle track. Final card line: "Original paper: not checked".

## Verification

| Check | Result |
| --- | --- |
| `ffprobe` on `out_en/fog_cloud_fv.mp4` | Exit 0; 38.300 s, 1080x1920, 24/1 fps, h264 video / aac audio, 2,317,373 bytes |
| Full decode (`ffmpeg -v error -i … -f null -`) | Exit 0, no decode errors |
| Length rule | 38.3 s, inside 30–45 s; one rebuild after the review fixes, no further corrective rebuild |
| Narration timing | 87 words; scene starts unchanged at 0, 6.359, 12.331, 18.428, 25.061, 30.530 s; second hook at 12.33 s (a hypothesis near the 10 s marker, not a validated retention result); closing card from 32.530 s |
| Loudness (ebur128) | I = -16.3 LUFS, LRA 2.4 LU, true peak **-3.0 dBFS** (inside the required <= -1.0 dBFS) |
| Visual spot check | `out_en/fog_cloud_qc_open.png` at 1 s, `out_en/fog_cloud_qc_hook.png` at 13.5 s, `out_en/fog_cloud_qc_limit.png` at 31.5 s and `out_en/fog_cloud_qc_final.png` at 34 s show the AI-generated ground-level fog behind heading/source cards, droplets label with arrow, can-say / cannot-say panels and two-line keyword captions inside the desktop safe-area estimate. The final card carries "Original paper: not checked" and the bottom caption reads "A cloud you can" / "walk through". On-device smartphone check remains open. |
| Captions | `out_en/fog_cloud.srt` holds the full narration for accessibility; burned-in text stays two keyword lines per scene and is not duplicated by an uploaded subtitle track. |

SHA-256 hashes:

| File | SHA-256 |
| --- | --- |
| `out_en/fog_cloud_fv.mp4` | `a19b65d35178e33ab13d66f6268ec59a9001897ffa948db1a335c26b54be3863` |
| `build_fog_cloud.py` | `64a6f13ba75d17309988aa6daedf103b02dc5b127d9b57ebc7d12fe5f82eba4b` |
| `out_en/fog_cloud_script.md` | `8dda6971a25b3f6da770ba7fa1c68bbfa668e7b340548611b720d6e12b3784f3` |
| `out_en/fog_cloud_description.md` | `59a64efdac7af0a007204ee1779b5844389eb4c598b91e58a3c646bade2c89ab` |
| `out_en/fog_cloud_disclosure.md` | `bd36d71e2f70469dbc86b3c975fc7a8f5af98bdd09d907cd39235e213cbda515` |
| `assets/ai_fog_cloud/fv_clip.mp4` | `06bc3bb6cff95507da30a98672c693672c430ea3fd9260c0637a6ca08b6bae67` |
| `assets/ai_fog_cloud/bg1.png` | `1552a82fe3b33807a722c469f3812cec2a97ec0e59b836cbe0a071caa97ae68d` |
| `assets/ai_fog_cloud/bg4.png` | `f473096378d156b4a9ad7e4c2d9d0e391d9e70a8e4de4afccf7703a21b40e193` |
| `assets/ai_fog_cloud/bg7.png` | `45724f7fcb090f3bbac7c4da38d2ed9a04692a529669ce57d29ba528c10f02e8` |

## Gate (2026-11-29)

- Fresh review of the final corrected file: `out_en/review_google_fog_cloud.md` (verdict 修正必要). Findings adjudicated: keyword-only captions, duplicate chapter-card text, "Original paper: not checked" and the no-question-mark hook are SPEC/style. The NESDIS mispronunciation, opening silence, non-fog background and stale final caption were fixed before this review. UI overlap is a real-device check. No blocking change; upload permitted.
- Upload: done; private, scheduled 2027-01-01 21:30 JST, video ID `FLRw2FsLUmA`.
- Synthetic-content declaration: audio yes (Kokoro), visuals AI-generated FreeVideo / MiniMax H3 ground-fog frames, music not synthetic (魔王魂). API sets `containsSyntheticMedia=True`; bsk is uninstalled, so no Studio visual check here.
- Human gates before publishing: listen through the whole video and check the smartphone safe area.
- Publication slot: 2027-01-01 21:30 JST.
API verification: `videos.list` returned `privacyStatus=private`, `publishAt=2027-01-01T12:30:00Z`, `uploadStatus=uploaded`.
