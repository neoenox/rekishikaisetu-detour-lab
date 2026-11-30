# Rainbow color order — build and verification record (2026-11-29)

## Result

- Working title: **"A Rainbow Keeps Its Colors in Order #Shorts"** (no question mark). Parent slot: 2026-12-28 21:30 JST (`2026-12-28T12:30:00Z`). Uploaded and private, scheduled for that slot; video ID `xwu1pbOtZ6U`.
- File: `out_en/rainbow_order_fv.mp4`. Build: `build_rainbow_order.py`. Script: `out_en/rainbow_order_script.md`. Description / disclosure drafts: `out_en/rainbow_order_description.md`, `out_en/rainbow_order_disclosure.md`. Accessibility narration: `out_en/rainbow_order.srt`.
- Narration: 90 words, local Kokoro-82M `af_heart` at speed 0.88. Music: 魔王魂 "Piano 12" at 0.06 volume, not synthetic.
- Background: seven 1080x1920 frames extracted from one AI-generated FreeVideo / MiniMax H3 rainbow clip (see deviation below). Heading/source cards, wavelength/reversal label panels, one legend arrow inside a panel and two-line keyword captions are overlays on those frames. No vector artwork, photo, stock image or real footage is background.
- Structure: contradiction with **no number** in the first sentence (parent-review fix); direction of answer at 5.60 s; second hook (reversal) at 10.68 s; at most three sourced claims; last scene separates what we can say from what the checked sources do not give; "Original paper: not checked" on the final card. The uncertainty card is held for 6 s so it stays visible through "Our sources list six and seven".

## Sources opened directly with `read`

| Organization | URL | Exact wording used | Claim | Primary / secondary |
| --- | --- | --- | --- | --- |
| NOAA NESDIS, "What Causes a Rainbow?" (2 September 2025; content produced by NASA Space Place / JPL for NESDIS) | https://www.nesdis.noaa.gov/about/k-12-education/optical-phenomena/what-causes-rainbow | "Violet (the shortest wavelength of visible light) bends the most, red (the longest wavelength of visible light) bends the least." / "Violet will be on the bottom and red on the top." / "The secondary rainbow will have the order of the colors reversed, too, with red on the bottom and violet on the top." | Claim 1: wavelength-dependent bending fixes the primary order; a second reflection reverses it. Also the no-number opening contradiction | Secondary (official agency K–12 explainer) |
| University of Arizona, Wyant College of Optical Sciences, Outreach at OSC, "Rainbows" | https://wp.optics.arizona.edu/oscoutreach/rainbows/ | "Rainbows are always in order of wavelength from longest to shortest: red, orange, yellow, green, blue and violet." / "Show that the order of colors will always be the same based on wavelength." | Claim 2: order follows wavelength and repeats | Secondary (university optics outreach page) |
| Met Office, "Rainbows: optical wonders" | https://weather.metoffice.gov.uk/learn-about/weather/optical-effects/rainbows | "The classic order is red, orange, yellow, green, blue, indigo, and violet (ROYGBIV), with red having the longest wavelength and violet the shortest." / "a rainbow actually contains a continuous range of hues—far more than the human eye can distinguish." | Claim 3: seven-color mnemonic vs continuous hues; basis for the band-count limit only, no longer the hook number | Secondary (national meteorological service explainer) |
| NASA Science, Webb telescope spectroscopy explainer (corroboration only) | https://science.nasa.gov/mission/webb/science-overview/science-explainers/spectroscopy-101-types-of-spectra-and-spectroscopy/ | "(Rainbows are spectra that appear naturally when sunlight passes through water droplets, which act like prisms.)" | Context only; not a counted claim | Secondary (agency explainer) |

All four pages were opened on 2026-11-29 and their wording confirmed in the page bodies. **Original paper: not checked. We did not check the original paper.** None of the cited pages is a primary research paper. The number seven appears only in scene 4 (Met Office mnemonic) and in the last scene's evidence-limit comparison; the University of Arizona page lists six. Nothing was calculated by us. Parent review rejected the earlier numbered hook ("Seven classic colors always run red to violet") as self-contradictory with that six/seven comparison; the opening now says "Classic rainbow colors run red to violet, except the second bow, which flips them." No browser backend was substituted for `read`.

## AI background and the recorded deviation

- Generation attempted once with FreeVideo (MiniMax H3), local ComfyUI at `http://127.0.0.1:8188`, 384x704, 6.0 s, `quality='fast'`, six sampling steps, seed 20261228. Prompt id: `43cb2975-e776-4468-b805-a7172f19f8c8`.
- The job ended in `execution_error` at `FreeVideoGenerate`: "MemoryError: RAM guard: system_or_commit_pressure… Windows commit headroom exhausted" (0.228 GiB headroom against a 0.250 GiB emergency floor, with a competing job in the shared queue). No mp4 was produced; the queue is now clear of this job.
- **Deviation:** per the background-media rule, an already-generated topic-appropriate AI clip was reused instead of vector artwork: `assets/ocean2500/rainbow/clip1.mp4` (FreeVideo / MiniMax H3, previously checked for the older rainbow video and visually re-checked on 2026-11-29: primary bow with red outer band and violet inner band, plus a faint secondary bow). It was copied to `assets/ai_rainbow_order/reused_clip.mp4`; frames at 0.3, 1.1, 1.9, 2.7, 3.5, 4.3 and 5.1 s were extracted to `assets/ai_rainbow_order/bg1-7.png`. The description and the synthetic-content draft state that the clip was reused and that a fresh generation attempt failed at the RAM guard.
- Arrows that pointed at arbitrary parts of the AI bow were removed during visual QC; only a legend arrow inside a text panel remains. The visible rainbow is the AI frame, not a Pillow drawing.

## Build details

- One pre-build audio measurement, one successful build, and one corrective rebuild after parent review. The corrective rebuild changed only scene 1 narration/heading, removed the hook number, and delayed the final-card cut from +2 s to +6 s into the last scene. No other scene text, source, or background changed.
- Audio chain: per-scene Kokoro WAVs, 0.2 s gaps, 1.0 s tail; BGM mixed at `volume=0.06`; `loudnorm=I=-14:TP=-1.5:LRA=11` followed by `alimiter=limit=0.7:attack=5:release=50:level=0`. Encoded with libx264 yuv420p and AAC 192k at 24 fps.
- Narration duration 39.031 s; scene starts 0, 5.598, 10.684, 17.519, 25.437, 29.641 s; scene durations 5.60, 5.09, 6.84, 7.92, 4.20 s, all inside the 3–9 s rule. The uncertainty card stays up from 29.641 s to 35.641 s; the final card runs from 35.641 s to the end.
- Burned-in captions are two keyword lines per scene; the SRT carries the full narration and is not uploaded as a visible subtitle track.

## Verification

| Check | Result |
| --- | --- |
| `ffprobe` on `out_en/rainbow_order_fv.mp4` | Exit 0; container 39.100 s, 1,814,706 bytes; video h264 1080x1920 24/1 fps, audio AAC |
| Full decode (`ffmpeg -v error -i … -f null -`) | Exit 0, no decode errors |
| Length rule | 39.100 s container / 39.031 s narration, inside 30–45 s |
| Loudness (ebur128) | I = -16.4 LUFS, LRA 2.4 LU, true peak **-2.9 dBFS**, inside the required <= -1.0 dBFS |
| Captions / SRT | Six scenes plus final card; two burned-in keyword lines each; SRT starts 0, 5.598, 10.684, 17.519, 25.437, 29.641 s; scene 1 text matches the corrected narration |
| Visual spot check | `out_en/rainbow_order_qc_1s.png`, `qc_11s.png`, `qc_32s.png`, `qc_37s.png`: AI rainbow visible, no number on the opening card, uncertainty card still up at 32 s with "six and seven", and "Original paper: not checked" on the final card. Desktop safe-area estimate only; real-device UI overlap remains an open parent-review check. |

SHA-256 hashes:

| File | SHA-256 |
| --- | --- |
| `out_en/rainbow_order_fv.mp4` | `17017e578f21ecadd46c2788628a26af9acac23ddb5da0f9851991027573f2da` |
| `assets/ai_rainbow_order/reused_clip.mp4` | `e603ba77eadef5e5498e8cdad8e6efc86f00134f12de2fb8a06f4dd640e8d403` |
| `assets/ai_rainbow_order/bg1.png` | `786eb025cf94dfe7769a4b6fa225107b867a9073c362524a7ae5da3f9d232a20` |
| `assets/ai_rainbow_order/bg4.png` | `0440050d6f75c1d98d12593f5ba407144df352974b1c5fc066ab1709eb115189` |
| `assets/ai_rainbow_order/bg7.png` | `9b6f443b41d685f531bd508920822c024048b7a112ce1da9a47b6758a0852210` |
| `build_rainbow_order.py` | `5615ad05cf4ffd614f765c22be8b23bee95231e3f4fd1c6995a8915042c3f4c0` |
| `out_en/rainbow_order_script.md` | `717f83696b667660f5a86001f696b3e37aafbb961522e79d63c7110325966fea` |
| `out_en/rainbow_order_description.md` | `9b0901161f6d181b260adb20d1876b5c72e6fabcba7eaec36c65eb851cb448f7` |
| `out_en/rainbow_order_disclosure.md` | `e2377dd7784415d455ebed4ea60371b728364aa93316193031a0c776cd6c608f` |
| `out_en/rainbow_order.srt` | `45f0054244276b46abb229ab63ef7d6f0ca9976fedd9751dace35ab64186fad9` |

## Parent review / upload gate (2026-11-29)

- Fresh review of the final corrected file: `out_en/review_google_rainbow_order.md` (verdict 修正必要). Findings adjudicated: source-label abbreviations, "Original paper: not checked", keyword-only captions and the no-question-mark hook are SPEC/style choices; the numbered "Seven classic colors" contradiction was fixed before this review, and the uncertainty card now covers the six/seven evidence-limit line. UI overlap is a real-device check. No blocking change; upload permitted.
- Upload: done; private, scheduled 2026-12-28 21:30 JST, video ID `xwu1pbOtZ6U`.
- Synthetic-content declaration: audio yes (Kokoro `af_heart`), visuals yes (AI-generated FreeVideo / MiniMax H3 frames, reused clip), music not synthetic (魔王魂). API sets `containsSyntheticMedia=True`; bsk is uninstalled, so no Studio visual check will be performed here.
- Real-device UI overlap check remains open.
- Publication slot: 2026-12-28 21:30 JST.
API verification: `videos.list` returned `privacyStatus=private`, `publishAt=2026-12-28T12:30:00Z`, `uploadStatus=uploaded`.
