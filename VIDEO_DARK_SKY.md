# Dark sky (Olbers' paradox) — build and verification record (2026-11-30)

## Result

- Title: **"The Night Sky Is Dark for a Reason #Shorts"** (no question mark; 42 characters). Planned slot: **2027-01-15 21:30 JST**.
- File: `out_en/dark_sky_fv.mp4`. Build: `build_dark_sky.py`. Script: `out_en/dark_sky_script.md`. Description / disclosure drafts: `out_en/dark_sky_description.md`, `out_en/dark_sky_disclosure.md`.
- Narration: 91 words, local Kokoro-82M `af_heart` at speed 0.88. Music: 魔王魂 "Piano 12" at 0.06 volume, not synthetic.
- Background: seven different, more tightly cropped frames from an already-checked AI-generated FreeVideo / MiniMax H3 star-field clip (`assets/ai_dark_sky/dark_sky_source_clip.mp4`, copied from `assets/ai_star_twinkle/star_twinkle_clip.mp4`, original ComfyUI prompt `bc6e0e4c-6397-4d2a-8d62-331aa9aa8ef1`, 320x576, 4 s, `fastest`). Heading/source cards, arrows, star markers, small labels, the can-say / cannot-say panels and two-line keyword captions are overlays on those frames. No vector artwork, hand-drawn scenery, photo, stock image or real footage is background. Built and machine-checked; ready for parent review, not published.

## Sources opened directly with `read`

| Organization | URL | Exact wording used | Claim | Primary / secondary |
| --- | --- | --- | --- | --- |
| NASA Science, "Overview" (1 Sep 2020) and "Universe glossary" (17 Feb 2026) | https://science.nasa.gov/universe/overview/?full=1 ; https://science.nasa.gov/universe/glossary/ | "Around 13.8 billion years ago, the universe expanded faster than the speed of light for a fraction of a second, a period called cosmic inflation." / glossary "big bang": "A widely accepted model of the universe that explains its observed properties by postulating that it originated as a tiny, superdense, rapidly expanding fireball about 13.8 billion years ago." | Opening contradiction and checked number (13.8 billion years) | Primary as first-party NASA pages; secondary as research evidence — an overview and a glossary, not the original paper |
| ESA Science & Technology, "Cosmology" (last update 1 Sep 2019) | https://sci.esa.int/web/education/-/35775-cosmology | "He deduced that in an infinite Universe of infinite age, there would be an infinite number of stars. If you were, therefore, to look in any direction in the sky, your line of sight would eventually hit on a star's surface." / "He suggested that the Universe is not old enough to fill the night sky with light. He reasoned that while the Universe may be infinite in size, there has not been enough time since it first came into being for starlight to reach us from the farthest corners of space." | Scenes 2 and 4: the paradox and the finite-time direction of the answer | Primary as a first-party agency education page; secondary as research evidence — an explainer, not the original paper |
| Penn State, ASTRO 801, "Olbers' Paradox" | https://courses.ems.psu.edu/astro801/content/l10_p2.html | "the surface brightness of the night sky should be the same as the Sun's, so the night sky should be as bright as the daytime sky." / "Because the universe is not infinitely old, the answer is number 3 listed above. Since light takes time to reach us, we can see only those objects that are near enough to us that their light has reached us." | Scene 3: fainter but more numerous distant stars; daytime-bright expectation | Primary as a first-party university course page; secondary as research evidence — teaching notes, not the original paper |
| University of Oregon, "Olbers's Paradox" | https://pages.uoregon.edu/imamura/123cs/lecture-5/olbers.html | "The fact that the Universe has a finite age is the principal explanation of Olbers's Paradox." | Read for corroboration only; no fourth spoken claim | Primary as a first-party university lecture page; secondary as research evidence — lecture notes, not the original paper |

All five URLs (two NASA pages plus three others) were opened on 2026-11-30 and their wording confirmed in the page bodies. No browser backend was substituted. **We did not check the original paper.** None of the checked pages is a primary research paper. The only spoken number, 13.8 billion years, is quoted from the NASA pages; it is not our calculation. Three sourced claims are used: NASA (scene 1), European Space Agency (scenes 2 and 4, one claim), Penn State (scene 3). "ESA" appears only as a short on-screen label; the narration says "The European Space Agency". The University of Oregon page is corroboration only.

## AI background generation, failure, tighter crop and reuse

- One low-memory FreeVideo (MiniMax H3) job was submitted with the shared queue free (`QUEUE_BEFORE (0, 0)`): 384x704, 6.0 s, `quality='fast'`, `base_steps=6`, seed `2026113015`, prompt id **`e5bfb104-829e-4eef-8e3e-4e4926a45e60`**. ComfyUI history reported `status_str=error`, `outputs={}`, `exception_type=RuntimeError`, cause `FreeVideo generation failed (exit 1) / Cause: MemoryError: RAM guard: system_or_commit_pressure`, stage `encoder_compute` (working RAM 1.73 GiB / budget 11.37 GiB; Windows commit headroom 0.244 GiB against a 0.250 GiB floor). No mp4 was produced; no vector art, photo or real footage was substituted.
- Deviation recorded under `SPEC.md` §4: an already-checked topic-appropriate AI star-field clip from `assets/ai_star_twinkle/star_twinkle_clip.mp4` was reused. Parent asked for a tighter crop after seeing the uncropped frames; each of the seven frames is now cropped from the 320x576 source to 192x344 at offset (64, 56) — 60% of each source dimension, about 1.67x closer — then scaled to 1080x1920. Frames are taken at 0.2, 0.7, 1.2, 1.7, 2.2, 2.7 and 3.2 s, one per scene and the closing card. The frames are illustrations, not evidence. FreeVideo code is Apache 2.0; the MiniMax H3 weights use the MiniMax H3 Community License (details in `SPEC.md` §5).

## Build details

- Command (single final assembly, exit 0):
  `PYTHONPATH=E:\yt-shorts-kit C:/Users/neoen/AppData/Local/Programs/Python/Python312/python.exe build_dark_sky.py`
- Pattern based on `build_shadow_sharpness.py`: Kokoro scene WAVs trimmed of leading silence, concatenated with 0.2 s gaps and a 1.0 s tail; ffmpeg image concat with per-scene durations from the actual audio; `scale=1080:1920,fps=24`; H.264 yuv420p video; AAC 192 kbit/s audio. 魔王魂 mix at 0.06 volume, `loudnorm=I=-14:TP=-1.5:LRA=11` and `alimiter=limit=0.7:attack=5:release=50:level=0`. Fonts: Noto Sans JP Bold / Medium / Regular.
- Scene starts: 0.0, 7.518, 13.648, 20.496, 26.151, 32.110 s; audio duration 38.701 s. Scene spans: 7.52, 6.13, 6.85, 5.66, 5.96, 6.59 s (all inside 3–9 s). Second hook (scene 2, European Space Agency) at 7.52 s; Penn State turn at 13.65 s. Closing card starts at 34.110 s and carries **"Original paper: not checked"**.
- `out_en/dark_sky.srt` carries the full narration for accessibility and is not uploaded as a visible subtitle track; burned-in captions remain two keyword lines per scene.

## Verification

| Check | Result |
| --- | --- |
| `ffprobe` on `out_en/dark_sky_fv.mp4` | Exit 0; 38.800 s container, 1080x1920, 24/1 fps, 931 frames, h264 video / aac audio, 1,713,083 bytes |
| Full decode (`ffmpeg -v error -i … -f null -`) | Exit 0, no decode errors |
| Length and scene rule | 38.8 s inside 30–45 s; six scenes, each 5.66–7.52 s |
| Narration timing | 91 words; starts 0, 7.518, 13.648, 20.496, 26.151, 32.110 s; closing card from 34.110 s (`out_en/dark_sky_scene_starts.json`) |
| Loudness (ebur128) | I = -16.0 LUFS, LRA 1.6 LU, true peak **-2.9 dBFS** (≤ -1.0 dBFS) |
| Visual spot check | `out_en/dark_sky_qc_open.png` at 2 s, `out_en/dark_sky_qc_hook.png` at 14 s, `out_en/dark_sky_qc_split.png` at 27 s and `out_en/dark_sky_qc_final.png` at 36 s show the tighter AI star field behind heading/source cards, a bright-point arrow, the fainter/more-stars arrows, the can-say / cannot-say split and two keyword caption lines inside the desktop safe-area estimate. The final card reads "Original paper: not checked". On-device smartphone check remains open. |
| Captions | `out_en/dark_sky.srt` holds the full narration; burned-in text is keyword-only and is not duplicated by an uploaded subtitle track. |

SHA-256 hashes:

| File | SHA-256 |
| --- | --- |
| `out_en/dark_sky_fv.mp4` | `6e688227cf22d8c526e5c33e361c050e76d218d636ec9b562011c369dc58194e` |
| `build_dark_sky.py` | `ee54beec4f6cc6d7a9ac6d3dea084c2248e30ba12ba698ba118631a6e6e39164` |
| `out_en/dark_sky_script.md` | `575ef8457cced42a391eee81cc4a8b0c7e45a3c7a22fff0afc42e19a868fedca` |
| `out_en/dark_sky_description.md` | `a185f5d1a35209079c7c62fb5e46ba3e475a232069c799f4a8f61a6a0ab4150d` |
| `out_en/dark_sky_disclosure.md` | `275b6a958ff2b19b9713bfbb1ea7a164f88e07642a5b9868cfea4308c6cf4c7a` |
| `out_en/dark_sky.srt` | `550b7fe89e9822d46fd0f447ec21d1ecfb9cc7293a6d2715722a8666da5a90de` |
| `out_en/dark_sky_scene_starts.json` | `1688e9bf2ce90618536b80e235faea1d7a6da5f2b98f8e9e9faee62e9ab810ce` |
| `assets/ai_dark_sky/dark_sky_source_clip.mp4` | `6c32cb471b396699d94e6746eddaed2b279b2402b5cc994fa438f50d7e0391d9` |
| `assets/ai_dark_sky/bg1.png` | `eed7f8773d3ec2067772032332f69ec29099ef7068675978893a9e2fd9a02b29` |
| `assets/ai_dark_sky/bg4.png` | `cc62fa87e5fef8d2adb7c7463022ef5b757e364aefe004054aba5b42e83d5c7c` |
| `assets/ai_dark_sky/bg7.png` | `e4f29cc44c27495f6bdd7a821e680b5520cc9f7344075f1cd093a0e53abe3e74` |

## Gate (2026-11-30)

- Fresh review of the final file: `out_en/review_google_dark_sky.md` (verdict 修正必要). Findings adjudicated: keyword-only captions, "Original paper: not checked", static AI star-field frames and the no-question-mark hook are SPEC/style. The suggestion to add cosmic expansion/redshift would require a checked source and a fourth claim, so it is rejected; UI overlap is a real-device check. No blocking change; upload permitted.
- Upload: done; private, scheduled 2027-01-15 21:30 JST, video ID `FqN4Dqo-dng`.
- Synthetic-content declaration: audio yes (Kokoro `af_heart`), visuals AI-generated FreeVideo / MiniMax H3 star-field frames, music not synthetic (魔王魂). API sets `containsSyntheticMedia=True`; bsk is uninstalled, so no Studio visual check here.
- Human gates before publishing: listen through the video and check the smartphone safe area. Record 16–24 h metrics after publication.
- Publication slot: 2027-01-15 21:30 JST.
API verification: `videos.list` returned `privacyStatus=private`, `publishAt=2027-01-15T12:30:00Z`, `uploadStatus=uploaded`.
