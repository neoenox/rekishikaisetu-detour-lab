# Produced Short — "Stars hidden in the daytime"

Status: rebuilt 2026-12-06 for SPEC §4 compliance (per-scene AI clips via shorts_pipeline; heading/source cards, captions) and re-reviewed (review_google_video_stars_local.md, 修正必要 → src/caption fixes applied). Re-uploaded as private via the YouTube Data API the same day, scheduled **2026-12-12 21:30 JST**; new video ID `DLFmzyfY4h8` (https://www.youtube.com/shorts/DLFmzyfY4h8). Previous upload `DhnegOx_XKM` superseded.

Files: `build_stars.py`, `out_en/stars_fv.mp4` (canonical), `out_en/stars_script.md`, `out_en/stars.srt`, `out_en/stars_scene_starts.json`, `out_en/stars_description.md`, `out_en/stars_disclosure.md`. Derived files use the `stars_` prefix in `out_en/`: `stars_scene1.wav` … `stars_scene5.wav`, `stars_narration.wav`, `stars_overlay1.png` … `stars_overlay5.png`, `stars_list.txt`.

## Sources — re-opened directly with `read` on 2026-11-28

All five source URLs were opened directly and every quoted passage in `out_en/stars_script.md` §1 was confirmed. **No URL failed on 2026-11-28.** The failed URLs from the earlier research pass are recorded in the script and none is used.

| Organization | URL | Confirmed wording / use |
| --- | --- | --- |
| NASA (APOD) | https://science.nasa.gov/image-article/apod-2000-november-06-heaven-on-earth/ | "As the Sun rises in the East, wonders of the night sky become less bright than the sunlight scattered by our own Earth's atmosphere , and so fade from view." (space before the comma on the page) — scene 2 |
| NASA (APOD) | https://science.nasa.gov/image-article/apod-2000-july-25-why-stars-twinkle/ | "To the best the human eye can see, stars are so far away they appear the same as would infinitesimal points of light." — scene 3 |
| NASA (Night Sky Network) | https://science.nasa.gov/solar-system/skywatching/night-sky-network/augusts-night-sky-notes-the-great-rift/ | "The Milky Way is huge, but it is also rather faint, and our eyes need time to truly adjust to the dark and see it in any detail. Avoid bright lights as they will ruin your night vision." — scene 4 |
| NASA (Night Sky Network) | https://science.nasa.gov/solar-system/skywatching/night-sky-network/weird-ways-to-observe-the-moon/ | "the point of polarized sunglasses is to dramatically reduce glare, and so they allow your eyes to pick out some lunar details!" / "Surprisingly, wearing sunglasses even helps during daytime observations of the Moon." — corroboration only, not named in the narration |
| Astronomical Society of the Pacific, hosted by NASA JPL Night Sky Network | https://nightsky.jpl.nasa.gov/media/documents/resources/BigAstronomyBLVManual2023.pdf | "Understand that stars do not all have the same brightness." / "apparent magnitudes, or the brightness of an object as seen from here on Earth" (PDF pages 15–16) — corroboration only, not named in the narration |

All are secondary explainers or a hosted outreach toolkit. **We did not check the original paper.** The exact on-screen line `Original paper: not checked` appears in scene 5's heading card, as on the earlier episodes.

## Script and captions

Five scenes, 81 words. The heading and the opening have no question mark; the opening states the contradiction without a number because no opened source gives a star count (the documented exception in the script). Three sourced claims, each naming NASA, occupy scenes 2–4. Scene 5 separates what we can say ("light hides stars") from what we cannot say yet (the twilight count) and returns to the opening idea ("Night: stars. Day: one."). Burned-in captions are keyword-only and limited to two lines per scene; the separate `out_en/stars.srt` carries the full narration for accessibility and must not be uploaded as a visible subtitle track.

The research draft's "NASA:" prefixes are spoken as "NASA says" so the organization is named in the audio. Scene 5 was tightened to an explicit can-say / cannot-say-yet close; the script file records the final wording and counts.

## Build details

Command (single build, exit 0; ~111 s):

```
PYTHONPATH=E:\yt-shorts-kit C:/Users/neoen/AppData/Local/Programs/Python/Python312/python.exe build_stars.py
```

Pattern based on `build_moon.py` and the diagram-based `build_iceberg.py`:

- Voice: local Kokoro-82M `af_heart`, `en-us`, speed 0.88, synthesized scene by scene; 0.2 s gaps between scenes and a 1.0 s tail. No cloud TTS and no reused narration audio.
- Visuals: **purpose-drawn Pillow diagram frames made for this video**, one full-frame image per scene: night sky beside noon sky; scattered sunlight at sunrise with fading stars; point-like stars beside a bright sky; an eye with bright light and a clock for dark adaptation; a final can-say / cannot-say-yet split. No FreeVideo, no MiniMax H3, no AI-generated imagery, no real footage, no photo and no existing AI clip reused.
- Music: 魔王魂 "Piano 12" (`assets/bgm_maou/maou_bgm_piano12.mp3`) at **0.06** volume, mixed with narration and `loudnorm=I=-14:TP=-1.5:LRA=11`. The music is not synthetic.
- Fonts: Noto Sans JP Bold / Medium / Regular, installed on Windows.
- Assembly: ffmpeg image concat with per-scene durations from the actual audio; `scale=1080:1920,fps=24`; H.264 yuv420p video; AAC 192 kbit/s audio.
- Scene starts from `out_en/stars_scene_starts.json`: `0.0, 4.585333, 11.804667, 18.745292, 27.095292 s`; audio duration `35.477292 s`. Scene lengths: 4.59, 7.22, 6.94, 8.35 and 8.38 s (all within the 3–9 s target).

Disclosure text: `out_en/stars_description.md` and `out_en/stars_disclosure.md` state that only the voice is synthetic; the visuals are diagrams drawn for this video and the 魔王魂 music is not synthetic.

## Verification (run once after the build)

```
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames,codec_name -show_entries format=duration -of default=noprint_wrappers=1 out_en/stars_fv.mp4
```

→ `codec_name=h264`, `width=1080`, `height=1920`, `r_frame_rate=24/1`, `nb_frames=852`, `duration=35.500000` (ffprobe exit 0).

```
ffmpeg -v error -i out_en/stars_fv.mp4 -f null -
```

→ full decode **exit 0**, no errors.

Result: 35.50 s is inside the 30–45 s specification; 1080x1920 at 24 fps; full decode clean. Overlays 2, 4 and 5 were inspected as PNGs: headings, source labels, two-line keyword captions and the on-screen `Original paper: not checked` line are legible and fit inside the panels. The SRT timings follow the measured scene starts and carry the full narration.

## SHA-256 records

| File | SHA-256 |
| --- | --- |
| `out_en/stars_fv.mp4` | `2a562ddfe0e393d454e47467743630821f2e9247c2a0013ec6c8d9cde28c4eb2` |
| `out_en/stars_narration.wav` | `8de615715a7911226b87affe841e0fb064a285022b21846f907644e713cd6fd5` |
| `out_en/stars.srt` | `a21753b0e17ed57d08c4bc324c28b28fab2ff7f6149a3896aded583f725dc7ca` |
| `out_en/stars_scene_starts.json` | `f2f65096d5a8e334cded429a5af63bbdf9870e0dac04715d259acc3ce67760c0` |
| `build_stars.py` | `94ffe9a1547356cacc690bdb78e4099fb78b4d328c7f4f796b0b5bd0c98bbb68` |
| `out_en/stars_script.md` | `6ea74e24c2bed49403fd5ed9fbede37d826825f6acd0462b883abe1f9a73340f` |
| `out_en/stars_description.md` | `474513d3c8555ed01db5bbcde43dc617d6727ad8f784b9a64348c5209d9bfa16` |
| `out_en/stars_disclosure.md` | `296d807b82279f655b83a64b9a8fd9a0edef5c6e0f82f97be5f0846d5e6358e7` |

## Gate (2026-11-28)

- Fresh review: `out_en/review_google_video_stars.md` (verdict 修正必要). Findings adjudicated: "Original paper: not checked" stays per SPEC §4 and the existing channel convention; keyword-only captions stay per SPEC §2; the suggested question-mark hook is rejected by SHORTS_STRATEGY.md; UI overlap is a real-device check. No audio, visual, or factual defect. No blocking change; upload permitted.
- Upload: done; private, rescheduled to 2026-12-12 21:30 JST, video ID `DhnegOx_XKM`.
- YouTube "Altered or synthetic content" declaration uses `containsSyntheticMedia=True` via the Data API; the detailed text is in `out_en/stars_disclosure.md`.
- Human listen-through and real-device safe-area check: not done.
- Commit: not done.

The agent performed build and verification only; parent performed review and upload.
API verification: `videos.list` returned `privacyStatus=private`, `publishAt=2026-12-12T12:30:00Z`, `uploadStatus=processed`. The video ID is recorded in `out_en/upload_ids.json`.


## Rebuild (2026-12-06)
PR #8 の Google AI レビュー修正を反映し再ビルド。出力: out_en/stars.mp4 (5.15 MB)。
