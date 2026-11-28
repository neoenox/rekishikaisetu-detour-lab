# Produced Short — "The Straw Looks Bent but Is Not Bent #Shorts"

Status: built, machine-checked and visually corrected 2026-11-28, reviewed twice after correction the same day, uploaded as private via the YouTube Data API and scheduled for 2026-12-16 21:30 JST (video ID `6sJnvYdmrBs`, https://www.youtube.com/shorts/6sJnvYdmrBs). The opening/closing diagram defect and the missing ray kink were fixed before upload.

## Files

| File | What it is |
| --- | --- |
| `build_straw.py` | Single build script: local Kokoro narration, purpose-drawn Pillow diagrams with corrected refraction geometry, ffmpeg assembly, BGM, SRT |
| `out_en/straw_fv.mp4` | Canonical video: 1080x1920, 24 fps, 38.90 s, H.264 + AAC |
| `out_en/straw_script.md` | Final script: source check with exact quotes, six scenes, keyword captions, Strategy check |
| `out_en/straw_description.md`, `out_en/straw_disclosure.md` | Description and "Altered or synthetic content" declaration text |
| `out_en/straw.srt` | Full narration subtitles timed from measured audio; not burned in as visible subtitles |
| `out_en/straw_scene_starts.json` | Scene starts `[0.0, 2.668, 8.755292, 16.200625, 24.179292, 29.423292]` s; audio duration `38.843292` s |
| `out_en/straw_narration.wav`, `out_en/straw_scene1.wav` … `straw_scene6.wav` | Local Kokoro narration, one WAV per scene plus the joined track |
| `out_en/straw_overlay1.png` … `straw_overlay6.png`, `straw_overlay_final.png` | Full-frame purpose-drawn diagram frames; the closing card starts at 33.923 s |
| `out_en/straw_list.txt` | Image concat list: six timed segments plus the closing-card segment and final hold frame |

## Sources — opened directly with `read` on 2026-11-28

Three authoritative pages returned body text and were read. No browser backend was used. All three are **secondary explainers, not original research papers**. **We did not check the original paper.**

| Organization | URL | Exact wording confirmed | Use | Primary / secondary |
| --- | --- | --- | --- | --- |
| Oregon State University, Learning Introductory Physics with Activities (LIPA), "Section 11.5 Refraction" | https://lipa.physics.oregonstate.edu/sec_refraction.html | "Why does a straw in a glass of water look bent? Why do people look shorter in swimming pools? Why do mirages happen? The fact that light \"bends\" when moving from one medium to another helps answer all of these questions. This bending fundamentally results from a difference in the speed that light travels within different substances, which you can quantify using the index of refraction." | Scene 3: the straw case follows from light changing direction between substances because its speed differs | Secondary (university-authored course text). Not the original paper. |
| OpenStax, *University Physics Volume 3*, "1.3 Refraction" | https://openstax.org/books/university-physics-volume-3/pages/1-3-refraction | "This happens because light coming from the fish to you changes direction when it leaves the tank, and in this case, it can travel two different paths to get to your eyes." / "The changing of a light ray's direction (loosely called bending) when it passes through substances of different refractive indices is called refraction and is related to changes in the speed of light" | Scene 4: light leaving water changes direction; one object can appear in two places | Secondary (open university textbook). Not the original paper. |
| The Exploratorium, "Disappearing Glass Rods" (Science Snack) | https://www.exploratorium.edu/snacks/disappearing-glass-rods | "When light traveling through air encounters a glass surface at an angle, some of the light reflects. The rest of the light keeps going, but it bends or refracts as it moves from the air to the glass." | Scene 5: part of the light reflects at a boundary, the rest refracts | Secondary (museum education page about glass in oil, used only for boundary behavior). Not the original paper. |

URLs that returned 404 and were not used: https://www.exploratorium.edu/snacks/bent-stick and https://openstax.org/books/university-physics-volume-3/pages/1-4-refraction (the working OpenStax section is 1.3).

URL reported as navigation-only: https://www.exploratorium.edu/exhibit-phenomena/refraction returned HTTP 200 but only exhibit navigation items and titles, no explanatory wording. No claim was taken from it, and no browser backend was switched to.

## Script and captions

Six scenes, 85 words. The opening states the contradiction — "The straw looks bent but is not bent." — with no question mark and no number. The 2026-11-27 number-in-the-opening decision is not applicable because no checked page gives a number for the apparent shift; no number was invented or calculated. The answer's direction appears at 2.668 s, inside the 8-second target. Three sourced claims: Oregon State University (scene 3), OpenStax (scene 4), The Exploratorium (scene 5). Scene 6 separates "Can say: light bends" from "Shift: not in sources", carries the exact on-screen line **"Original paper: not checked"**, and cuts to a closing card at 33.923 s that returns to the opening idea. Burned-in captions are keyword-only, two lines per scene: "Straw looks bent" / "But it is not bent", "Refraction" / "Oregon State / OpenStax", "Speed changes" / "Ray bends — Oregon State", "Light turns" / "Appears in two places — OpenStax", "Some reflected" / "Rest refracts — Exploratorium", "Can say: light bends" / "Shift: not in sources". `out_en/straw.srt` carries the full narration for accessibility and is not uploaded as a visible subtitle track. No question-mark hook was adopted.

## Review fix applied (2026-11-28)

- Opening and closing diagrams: the solid straw is straight and the dashed apparent segment now ends **above** the real tip and laterally offset. Refraction makes the underwater part appear raised/shallower, never deeper. Labels read "looks raised".
- Scene 2: the solid yellow ray now kinks at the water-air surface; the dashed line is only the apparent-path guide below the surface, labelled "apparent path". Scene 4's back-traced ray now ends at a shallower apparent point on the real object's vertical line, labelled "shallower".
- Captions tightened within the two-line limit: "Not bent" became "But it is not bent", and "Two places — OpenStax" became "Appears in two places — OpenStax". Narration wording, all scene WAVs, SRT and all timings are unchanged.
- Final cosmetic fix after the re-review: in scene 2 "kink" was moved above the refracted ray to `(690, 600)`; in scene 4 "shallower" was moved above and left of the apparent-point circle and dashed guide to `(120, 940)`. No other drawing, narration, caption, timing or SRT value changed.


First build: single run on 2026-11-28, exit 0, wall time 109.35 s. Corrected rebuild after the review: one run, exit 0, wall time 4.90 s, reusing the unchanged scene WAVs:

```
PYTHONPATH=E:\yt-shorts-kit C:/Users/neoen/AppData/Local/Programs/Python/Python312/python.exe build_straw.py
```

- Voice: local Kokoro-82M `af_heart`, `en-us`, speed 0.88. The corrected rebuild reuses the six unchanged narration WAVs from the first build, so wording and timings are identical. No cloud TTS.
- Visuals: **purpose-drawn Pillow diagram frames made for this video** — a straw in water with an apparent offset, the surface path to an eye, a ray changing speed between air and water, OpenStax-style real/apparent positions, a reflecting and refracting boundary, a can-say / evidence-not-covered split, and the closing card. **No AI-generated image or video, no FreeVideo or MiniMax H3 clip, no real footage and no photo.** The diagrams are not synthetic media; the voice is.
- Music: 魔王魂 "Piano 12" (`assets/bgm_maou/maou_bgm_piano12.mp3`) at **0.06** volume, mixed with narration and `loudnorm=I=-14:TP=-1.5:LRA=11`. The music is not synthetic; no AI arrangement or training was used.
- Fonts: Noto Sans JP Bold / Medium / Regular, installed on Windows.
- Assembly: ffmpeg image concat from measured audio durations; `scale=1080:1920,fps=24`; H.264 yuv420p; AAC 192 kbit/s.
- Scene starts: `0.0, 2.668, 8.755, 16.201, 24.179, 29.423 s`; scene lengths `2.668, 6.087, 7.445, 7.979, 5.244, 8.420 s`; audio duration `38.843 s`. Scene 1 is 0.33 s shorter than the 3–9 s guide because the contradiction line is deliberately short; all other scenes and the total length are inside the specification. The closing card holds for the last 4.92 s of scene 6. These values are unchanged by the visual correction.

## Verification (run once after the build)

```
ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames -show_entries format=duration -of default=noprint_wrappers=1 out_en/straw_fv.mp4
```

Result: `codec_name=h264`, `width=1080`, `height=1920`, `r_frame_rate=24/1`, `nb_frames=933`, `duration=38.900000`, ffprobe exit 0.

```
ffmpeg -v error -i out_en/straw_fv.mp4 -f null -
```

Result: full decode **exit 0**, no errors. `ffmpeg` and `ffprobe` were resolved from the local WinGet install through `detour_ffmpeg.find_ffmpeg`, not from PATH. 38.90 s is inside the 30–45 s specification. Corrected overlays 1, 2, 4 and the closing card were inspected as PNGs: the apparent straw is raised, the scene-2 ray kinks at the surface, both "kink" and "shallower" labels are clear of lines and markers, the scene-4 apparent point is shallower, and all headings, captions, the "Original paper: not checked" line and the can-say / not-in-sources split are legible and unobstructed.

## SHA-256 records (after the build)

| File | SHA-256 |
| --- | --- |
| `out_en/straw_fv.mp4` | `5495222ccaa2ee8e56838de85b5904b0cdc599fbe75ca3e8656d1b98f783cdff` |
| `build_straw.py` | `8e1982f56812746f98958e9b063e7f8e17d2e125da9e2e69668d69c6a867e32e` |
| `out_en/straw_narration.wav` | `cf8ed157f92a6c6c90b0ddb4c3d0c43a84af10fcd39d22eaa84b101273064279` |
| `out_en/straw.srt` | `04b2263aaf456e63fd875032e02ae98c85c98269b018c7156de8da3e04fc9482` |
| `out_en/straw_scene_starts.json` | `2eb1284f6eb988a87700342f060164d490c9e2656fc63df33fbef77a558b4bbc` |
| `out_en/straw_script.md` | `08be2f46a8dbf3c08af207877bd051d417bdb8faa28bebc6d8ed75dbe20c8757` |
| `out_en/straw_description.md` | `df0e68c07a7656f9b3a30e80c7cca5bfa14145ec50db3131a6e24f6f00a47df3` |
| `out_en/straw_disclosure.md` | `a46a51bae06a43ad25511a798560dccd9615f747ec788bfced95d4c3b23b64b6` |

## Gate (2026-11-28)

- Fresh review of the final corrected build: `out_en/review_google_video_straw.md` (verdict 修正必要). Findings adjudicated: top/bottom keyword repetition is the established chapter-card style, the suggested question-mark hook is rejected by SHORTS_STRATEGY.md, and UI overlap is a real-device check. Physics diagrams were corrected in the previous cycle and the final review found no audio, factual, or overlap defect. No blocking change; upload permitted.
- Upload: done; private, scheduled 2026-12-16 21:30 JST, video ID `6sJnvYdmrBs`.
- YouTube "Altered or synthetic content": `containsSyntheticMedia=True` is set by the Data API; detailed text is in `out_en/straw_disclosure.md`.
- Human listen-through and real-device safe-area check: not done.
- Commit: not done.
API verification: `videos.list` returned `privacyStatus=private`, `publishAt=2026-12-16T12:30:00Z`, `uploadStatus=uploaded`. The video ID is recorded in `out_en/upload_ids.json`.
- Studio declaration check: done on 2026-11-28 in the neoenox Chrome profile on The Detour Lab (`UCVaaGEdA388lGHitFY9PNSw`). AI use = はい、AI を使用しました (checked); comments = オン / 管理 なし / コメント可能なユーザー 全員 / 並べ替え 人気順. No change was needed.
