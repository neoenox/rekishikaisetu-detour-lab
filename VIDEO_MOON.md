# Produced Short — "Moon Rock Is Grey, Yet the Moon Looks White #Shorts"

Status: uploaded as private via the YouTube Data API on 2026-11-27, scheduled for 2026-11-30 21:30 JST (video ID `DaT8eXm58CM`, https://www.youtube.com/shorts/DaT8eXm58CM). Seventh video for the channel.

Files: `build_moon.py`, `out_en/moon_fv.mp4` (canonical), `out_en/moon_script.md`, `out_en/moon.srt`, `out_en/moon_scene_starts.json`, `out_en/moon_description.md`, `out_en/moon_disclosure.md`. The earlier `out_en/moon_fv_reviewed.mp4` is an intermediate export with the old caption layout and wording; it is not the upload source.

Sources: ESA "Moon facts – Colour" — https://www.esa.int/ESA_Multimedia/Images/2021/09/Moon_facts_Colour ; NASA "Moonlight" — https://science.nasa.gov/moon/moonlight/ . Both are secondary explainer pages; original papers not checked. Additional NASA pages were used as corroboration and are listed in `out_en/moon_script.md`.

Revisions after user feedback:
- The first build used a single grey-Moon image for all five scenes. The user said it was boring because the same image was showing. Three additional moving clips were generated in `assets/ocean2500/moon/` with FreeVideo / MiniMax H3: clip2 (clouds drifting past the Moon), clip3 (Moon moving up-right against fixed stars), clip4 (slow zoom into the surface).
- clip4's zoom was too strong (Moon filled the frame and the heading panel sat over the surface), so the final build uses clip2 and clip3 only, alternating across scenes.
- The user then said the layout looked vertically shortened. The caption strip was at y1160–1480, leaving about 440 px of empty space below. `build_moon.py` now places the strip at y1480–1790 and the brand text at y1690, removing the gap.

Verification: 34.917 s, 1080x1920 24 fps, full decode exit 0. Loudness -15.6 LUFS / -1.4 dBTP. Frame extraction at 2 s and 18 s shows different Moon/cloud positions and the caption strip at the lower part of the frame.

Pre-upload gate (2026-11-27): fresh Google AI review of `out_en/moon_fv.mp4` saved as `out_en/review_google_moon_fv.md` (verdict "修正必要"). Findings adjudicated: "Original paper: not checked" stays per SPEC §4; keyword-only captions need not mirror every narration clause per SPEC §2; the unsourced "asphalt" hook is rejected per SPEC §4; real lunar-surface/shadow footage is out of scope for this build. No blocking change; upload permitted.

Not performed: human listen-through and real-device safe-area check. The private scheduled upload leaves time to finish these before 2026-11-30 21:30 JST.
API verification: `videos.list` returned `privacyStatus=private`, `publishAt=2026-11-30T12:30:00Z`, `uploadStatus=uploaded`. Studio confirms "AI used: yes" and comment moderation "Standard — hold potentially inappropriate comments"; the detail in `out_en/moon_disclosure.md` matches the description. The video ID is recorded in `out_en/upload_ids.json`.
