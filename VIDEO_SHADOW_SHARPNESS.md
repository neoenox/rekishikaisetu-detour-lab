# Shadow sharpness — build and verification record (2026-11-29)

## Result

- Title: **"A Shadow Gets Sharper With a Smaller Light #Shorts"** (no question mark; 50 characters). Uploaded and private, scheduled for **2027-01-08 21:30 JST**; video ID `XcFdmYRyAJg`.
- File: `out_en/shadow_sharpness_fv.mp4`. Build: `build_shadow_sharpness.py`. Script: `out_en/shadow_sharpness_script.md`. Description / disclosure drafts: `out_en/shadow_sharpness_description.md`, `out_en/shadow_sharpness_disclosure.md`.
- Narration: 91 words, local Kokoro-82M `af_heart` at speed 0.88. Music: 魔王魂 "Piano 12" at 0.06 volume, not synthetic.
- Background: seven different frames from one parent-supplied AI clip generated with FreeVideo (MiniMax H3), `assets/ai_shadow_sharpness/shadow_sharpness_clip.mp4` (ComfyUI prompt `e7ece610-a07f-47ed-a00f-96752bfedf49`, 320x576, 4 s, `fastest`): a small bright source and a dark object silhouette/shadow on a pale wall. Heading/source cards, arrows, small labels, the can-say / cannot-say panels and two-line keyword captions are overlays on those frames. No vector artwork, photo, stock image or real footage is background. Rebuilt and re-verified.

## Sources opened directly with `read`

| Organization | URL | Exact wording used | Claim | Primary / secondary |
| --- | --- | --- | --- | --- |
| NASA Science, "Why Do Eclipses Happen?" (14 Oct 2022) | https://science.nasa.gov/eclipses/geometry | "Even though the Sun is about 400 times bigger than the Moon, it is also about 400 times farther away. This makes the Sun and the Moon appear almost exactly the same size in our sky." / "The shadow comprises two concentric cones, a dark inner shadow called the umbra and a lighter outer shadow called the penumbra." | Opening contradiction and checked number (400 times; apparent size) | Primary as a first-party official NASA page; secondary as research evidence — a science explainer, not a paper |
| University of Colorado Boulder, Physics Undergraduate Labs, "Shadows" (updated 27 Mar 2026) | https://physicslabs.colorado.edu/demos/optics/geometrical-optics/straight-line-propagation/shadows | "Students observe how source geometry determines shadow sharpness. A point source (Mini Maglite) casts sharp shadows; an extended source (frosted bulb) produces penumbra." / "the foil pinhole converts it to an effective point source, producing sharp shadows in all orientations." | Scenes 2 and 4: point sources cast sharp shadows; a pinhole restores point-source behaviour | Primary as a first-party university physics lab page; secondary as research evidence — a teaching demo, not a paper |
| Exploratorium, "Eclipses of the Ring Light" (16 Nov 2023) | https://www.exploratorium.edu/snacks/eclipses-ring-light | "A big glowing source of light can be thought of as many small sources of light put together." / "These partially blocked areas, called penumbras, have an intermediate, lighter shadow—not as dark as the umbra of the darkest shadow, and not as bright as the unobstructed paper." | Scene 3: wide source as many small sources; umbra vs penumbra | Primary as a first-party museum education page; secondary as research evidence — a hands-on activity, not a paper |
| The University of Texas at Austin, "Law of Geometric Propagation" (14 Jul 2007) | https://farside.ph.utexas.edu/teaching/316/lectures/node126.html | "According to geometric optics, an opaque object illuminated by a point source of light casts a sharp shadow whose dimensions can be calculated using geometry." | Read as corroboration only; no fourth spoken claim | Primary as a first-party university lecture page; secondary as research evidence — lecture notes, not a paper |

All four pages were opened on 2026-11-29 and their wording confirmed in the page body. No browser backend was substituted. **We did not check the original paper.** None of the checked pages is a primary research paper. The only spoken number, 400 times, is quoted from the checked NASA page; it is not our calculation. Three sourced claims are used, one per sourced body scene. The title keeps the supplied contrast-style wording without a number: the checked 400-times figure compares the physical sizes of the Sun and Moon, not shadow sharpness, so putting it in the title would imply a claim the sources do not make. The contradiction and the number are in the opening sentence instead.

## AI background generation, failed attempts and final parent-supplied clip

- Original attempt: a topic-appropriate low-memory FreeVideo (MiniMax H3) job was submitted with 384x704, 6.0 s, `quality='fast'`, `base_steps=6`, seed `2026122908`, prompt id **`680bbe84-af91-4e24-814b-e15bd4aad192`**. `queue_state()` returned `(1, 0)`; the job returned no mp4 and no vector art, photo or real footage was substituted.
- Earlier fallback: frames from the checked AI mirror/curtain clip were used, but parent review found that imagery unrelated to shadows. Those frames are no longer in the final video.
- Our replacement attempt (2026-11-30) with the shared queue free (`QUEUE_BEFORE (0, 0)`), 384x704, 6.0 s, `quality='fast'`, `base_steps=6`, seed `2026122909`, prompt id **`f8454a0d-098e-467f-b680-63050ab1f506`**, ended in ComfyUI history `status_str=error`, `outputs={}`, `exception_type=RuntimeError`, cause `FreeVideo generation failed (exit 1) / Cause: MemoryError: RAM guard: system_or_commit_pressure`, stage `encoder_compute` (Working RAM 2.29 GiB / budget 10.27 GiB; Windows commit headroom 0.145 GiB against a 0.250 GiB floor). No mp4 was produced and the mirror clip was not reused as a fallback at that point.
- Final resolution: parent generated a usable AI shadow clip with FreeVideo / MiniMax H3, ComfyUI prompt **`e7ece610-a07f-47ed-a00f-96752bfedf49`**, 320x576, 4 s, `fastest`, copied from `output/FreeVideo/2026-11-29/05b0396a2e5947d38439a9d5c8564a0b/video.mp4` into `assets/ai_shadow_sharpness/shadow_sharpness_clip.mp4`. Seven distinct frames at 0.3–5.1 s were extracted into `assets/ai_shadow_sharpness/bg1-7.png` and scaled to 1080x1920, one per scene and the closing card. No further generation was run. One rebuild followed.
- FreeVideo code is Apache 2.0; the model weights use the MiniMax H3 Community License. License details are recorded in `SPEC.md` §5. The description and disclosure disclose AI-generated video, not real footage.

## Build details

- One corrective rebuild after the parent supplied the new clip; the first build and timing measurement preceded it. Scene starts: 0.0, 6.848, 11.639, 20.535, 25.224, 32.817 s; audio duration 38.090 s. The second hook (scene 3, Exploratorium) starts at 11.64 s, a hypothesis near the 10 s marker, not a validated retention result. Closing card begins at 34.817 s.
- Kokoro scene WAVs were trimmed of leading silence, concatenated with 0.2 s gaps and a 1.0 s tail; `out_en/shadow_sharpness.srt` carries the full narration for accessibility and is not uploaded as a visible subtitle track. Burned-in text stays two keyword lines per scene.
- ffmpeg concat of seven 1080x1920 overlay PNGs, 魔王魂 mix at 0.06 volume, `loudnorm=I=-14:TP=-1.5:LRA=11` and `alimiter=limit=0.7:attack=5:release=50:level=0`; h264 / yuv420p video and 192k AAC audio.
- Narration, title, source lines, three claims, keyword captions and the "Original paper: not checked" final card were unchanged across the corrective rebuild; only the seven background frames and the resulting video pixels changed.

## Verification

| Check | Result |
| --- | --- |
| `ffprobe` on `out_en/shadow_sharpness_fv.mp4` | Exit 0; 38.100 s, 1080x1920, 24/1 fps, h264 video / aac audio, 1,397,064 bytes |
| Full decode (`ffmpeg -v error -i … -f null -`) | Exit 0, no decode errors |
| Length rule | 38.1 s, inside the 30–45 s rule |
| Narration timing | 91 words; scene starts 0, 6.848, 11.639, 20.535, 25.224, 32.817 s; second hook 11.64 s; closing card from 34.817 s |
| Loudness (ebur128) | I = -16.2 LUFS, LRA 2.5 LU, true peak **-2.9 dBFS** (inside the required <= -1.0 dBFS) |
| Visual spot check | `out_en/shadow_sharpness_qc_open.png` at 1 s, `out_en/shadow_sharpness_qc_hook.png` at 12.5 s, `out_en/shadow_sharpness_qc_limit.png` at 26 s and `out_en/shadow_sharpness_qc_final.png` at 36 s show the new AI light-and-shadow frames (small bright source and dark silhouette/shadow on a pale wall) behind heading/source cards, sharp/blurry and umbra/penumbra arrows, the can-say / cannot-say split panels and two keyword caption lines inside the desktop safe-area estimate. No mirror/curtain frame remains. The final card reads "Original paper: not checked". On-device smartphone check remains open. |
| Captions | `out_en/shadow_sharpness.srt` holds the full narration for accessibility; burned-in text is keyword-only and is not duplicated by an uploaded subtitle track. |

SHA-256 hashes:

| File | SHA-256 |
| --- | --- |
| `out_en/shadow_sharpness_fv.mp4` | `cb94ad9a22fefcedbba593b89e1360671a654a53b0c60d4df3e33383b4cfa33f` |
| `build_shadow_sharpness.py` | `2b7d54b3ad20cb0d4ded69077c7d0ae101e46614a05f2c94d8715847ba796699` |
| `out_en/shadow_sharpness_script.md` | `d76d8f83340e2721e7e33f34b43e4133a487496b04f42024b3728e274e0de137` |
| `out_en/shadow_sharpness_description.md` | `9962c123771883d4111f6594d9b8e07b6480dcbaec38dc07ba6da27a688079bf` |
| `out_en/shadow_sharpness_disclosure.md` | `0c370487485a4fbbce7ea337dc294dbca0fa1b36b8737f728fd7ec344e0a7cd0` |
| `assets/ai_shadow_sharpness/shadow_sharpness_clip.mp4` | `df4c0ad8233fb259764f7aea2a403f759cc3603bfb3d16d66201c05c52fb5edd` |
| `assets/ai_shadow_sharpness/bg1.png` | `8b01584eb31ce301d7de4df569597d01bdc1df668dba8df97a60f8dc68232cf0` |
| `assets/ai_shadow_sharpness/bg4.png` | `2cee3126cd5e3726c36f3fce742e7ffecc3841f3f59a74e3c2a2bf68df08e048` |
| `assets/ai_shadow_sharpness/bg7.png` | `fc076680a0c7fe6cbc699cb7974c398f791ced415bcc9eb056e8c07229b58aa5` |

## Gate (2026-11-30)

- Fresh review of the final corrected file: `out_en/review_google_shadow_sharpness.md` (verdict 修正必要). Findings adjudicated: keyword-only captions, "Original paper: not checked", static AI frames and the no-question-mark hook are SPEC/style; requests for a moon/eclipse shot or foil-bulb footage are enhancements, not factual defects. The unrelated mirror/curtain background was replaced by generated light-and-shadow frames before this review. No blocking change; upload permitted.
- Upload: done; private, scheduled 2027-01-08 21:30 JST, video ID `XcFdmYRyAJg`.
- Synthetic-content declaration: audio yes (Kokoro `af_heart`), visuals AI-generated FreeVideo / MiniMax H3 light-and-shadow frames, music not synthetic (魔王魂). API sets `containsSyntheticMedia=True`; bsk is uninstalled, so no Studio visual check here.
- Human gates before publishing: listen through the video and check the smartphone safe area.
- Publication slot: 2027-01-08 21:30 JST. Record 16–24 h metrics after publication.
API verification: `videos.list` returned `privacyStatus=private`, `publishAt=2027-01-08T12:30:00Z`, `uploadStatus=processed`.
