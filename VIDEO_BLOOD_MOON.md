# Produced Short — A Total Lunar Eclipse Turns the Moon Red #Shorts

Status: built and revised 2026-11-27/28, reviewed 2026-11-28. Uploaded as private via the YouTube Data API on 2026-11-28, scheduled for 2026-12-09 21:30 JST (video ID `Pliu8dKOB6I`, https://www.youtube.com/shorts/Pliu8dKOB6I). Tenth episode for the channel.

Files: `build_blood_moon.py`, `out_en/blood_moon_fv.mp4` (canonical), `out_en/blood_moon_script.md`, `out_en/blood_moon.srt`, `out_en/blood_moon_scene_starts.json`, `out_en/blood_moon_description.md`, `out_en/blood_moon_disclosure.md`. Derived scene/overlay/list/audio files use the `blood_moon_` prefix in `out_en/`.

## Sources (opened and read with `read` on 2026-11-27)

- ESA, "Lunar eclipse" — https://www.esa.int/ESA_Multimedia/Images/2026/05/Lunar_eclipse (resolved to https://www.esa.int/media/lunar-eclipse-en-298207). Quoted: "During a lunar eclipse, also called a blood moon, Earth passes directly between the Sun and the Moon. The resulting shadow on the Moon turns it orange to dark red." Also: "When the Moon lies entirely within the ‘umbra’ region of full shadow, we witness a total lunar eclipse." Also: "Lunar eclipses can be seen from anywhere on the night side of Earth and often last for an hour or longer." Supports the opening number and scene 2. Secondary explainer; original paper not checked.
- NASA, "What You Need to Know About the November 2022 Lunar Eclipse" — https://science.nasa.gov/solar-system/moon/what-you-need-to-know-about-the-nov-2022-lunar-eclipse/. Quoted: "During a lunar eclipse, the Moon turns red because the only sunlight reaching the Moon passes through Earth's atmosphere." Also: "The blue light from the Sun scatters away, and longer-wavelength red, orange, and yellow light pass through, turning our Moon red." Supports scene 3. Secondary explainer; original paper not checked.
- NASA, "The Moon & Eclipses" — https://science.nasa.gov/moon/eclipses/. Quoted: "The same phenomenon that makes our sky blue and our sunsets red causes the Moon to turn reddish-orange during a lunar eclipse." Also: "It’s as if all the world’s sunrises and sunsets are projected onto the Moon." Supports scene 4. Secondary explainer; original paper not checked.
- NASA Space Place, "Why Is the Sky Blue?" — https://spaceplace.nasa.gov/blue-sky/en/. Corroboration only, not named separately in the narration. Secondary education page; original paper not checked.

No original paper was checked. Failed URLs are recorded in `out_en/blood_moon_script.md`.

## Rebuild (2026-12-06)
PR #8 の Google AI レビュー修正を反映し再ビルド。出力: out_en/blood_moon.mp4 (5.26 MB)。背景: assets/ai_blood_moon/ (clip1-5.mp4)。

## Build details

Command: `PYTHONPATH=E:\yt-shorts-kit C:/Users/neoen/AppData/Local/Programs/Python/Python312/python.exe build_blood_moon.py` (exit 0; `soundfile` and `kokoro-onnx` were installed into Python 3.12 because they were absent from this environment).

Pattern copied from `build_moon.py`: Kokoro `af_heart` (`en-us`, speed 0.88) narration synthesized per scene with 0.2 s gaps and 1.0 s tail; 5 scenes with two-line keyword overlays; existing AI-generated Moon clips `assets/ocean2500/moon/clip2.mp4` and `clip3.mp4` alternating; ffmpeg scale/fps/trim, red colour grade `colorchannelmixer=rr=1.0:gg=0.48:bb=0.30,eq=saturation=0.95`, overlay, concat; 魔王魂 "Piano 12" BGM at 0.10 volume mixed with narration and `loudnorm=I=-14:TP=-1.5:LRA=11`; AAC 192k audio; full-narration SRT timed from the scene starts. Script: 5 scenes, 90 words. Scene boundaries from `blood_moon_scene_starts.json`: 0.0, 6.622, 14.784, 22.387, 29.533 s (scene lengths 6.6, 8.2, 7.6, 7.1 and 7.9 s, all within 3–9 s).

Revision after review: the first build's narration pronounced the letters "ESA" as "Essa", so scene 2 now says "The European Space Agency says Earth passes between the Sun and Moon. The Moon sits fully inside Earth's umbra." Caption text, source label and timing structure are unchanged; the full agency name is spoken only in narration. The first colour grade left the Moon white/grey, so the ffmpeg grade was strengthened to a copper-red channel mix that reads as an eclipsed Moon; the grade is disclosed in `out_en/blood_moon_description.md` and `out_en/blood_moon_disclosure.md`.

No new footage was generated and no real eclipse footage was used. The visuals remain the AI-generated source clips after an ffmpeg colour grade; no still is presented as a real photo.

## Verification (run once after the final rebuild)

`ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames -show_entries format=duration -of default=noprint_wrappers=1 out_en/blood_moon_fv.mp4` → `width=1080`, `height=1920`, `r_frame_rate=24/1`, `nb_frames=899`, `duration=37.458333`.

`ffmpeg -v error -i out_en/blood_moon_fv.mp4 -f null -` with `DECODE_EXIT=0` (full decode, no errors).

Result: 37.46 s is inside 30–45 s; 1080x1920 at 24 fps; full decode exit 0.

SHA-256 after the audio change:

- `out_en/blood_moon_fv.mp4` — `182b985b093e614b3615f733fcb80042c3790b0ae5b039e3de01234e819b02b9`
- `out_en/blood_moon_narration.wav` — `215c12ded8a709e9da20cfb6eb262700edefebb3d5aecf013f11036f1bdc6599`
- `out_en/blood_moon_scene2.wav` — `687ae7b957e50877d3591e74d6751656fb8f22b7452eb3bcebe934a077baa5a2`
- `out_en/blood_moon.srt` — `7920e3f0c8db002ba93136629a1e963e12c5571e71698bbe6ca67fa3e96c344b`

Scene starts after the rebuild: 0.0, 6.622, 14.784, 22.387, 29.533 s; audio duration 37.499 s.

## Gate (2026-11-28)

- Review: `out_en/review_google_video_blood_moon.md` (verdict 修正必要). Findings adjudicated: "Original paper: not checked" stays per SPEC §4; keyword-only captions need not mirror full narration per SPEC §2; "cannot say yet" is the required uncertainty close, not an ambiguity to remove; UI overlap needs a real-device check. No blocking change; upload permitted.
- Upload: done; private, scheduled 2026-12-09 21:30 JST, video ID `Pliu8dKOB6I`.
- Human listen-through and real-device safe-area check: not yet done.
API verification: `videos.list` returned `privacyStatus=private`, `publishAt=2026-12-09T12:30:00Z`, `uploadStatus=uploaded`. The video ID is recorded in `out_en/upload_ids.json`.
