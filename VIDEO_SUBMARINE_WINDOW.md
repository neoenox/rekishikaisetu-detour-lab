# Produced Short — "Over 440 Atmospheres on DSV Alvin #Shorts"

Status: built and machine-checked 2026-12-07. Chat review applied (Google AI found issues, all fixed before build). Upload pending — YouTube daily upload quota still exceeded at 2026-12-07 06:02 JST (429 rateLimitExceeded); retry after quota recovery. Command: python upload_video.py upload submarine_window --title "Over 440 Atmospheres on DSV Alvin #Shorts" --video out_en/submarine_window.mp4 --schedule "<TBD> 21:30".

Topic chosen by user on 2026-12-06: option 1 (deep-sea submarine window) from four proposed directions.

## Sources (opened and read 2026-12-06)
- NOAA National Ocean Service, "How does pressure change with ocean depth?" — https://oceanservice.noaa.gov/facts/pressure.html. Quoted: "For every 33 feet (10.06 meters) you go down, the pressure increases by one atmosphere." and "At sea level, the air that surrounds us presses down on our bodies at 14.7 pounds per square inch."
- Wikipedia, "DSV Alvin" — https://en.wikipedia.org/wiki/DSV_Alvin. Quoted: five viewports, designed for over 6,000 m (previous limit 4,500 m); 2-inch (51 mm) titanium sphere pressure hull; plug hatch held in place by water pressure above it.

The 440+ atmosphere figure is derived from NOAA's rate at 4,500 m (14,764 ft / 33 ≈ 447), rounded down to avoid overstating. No original engineering paper was read.

## Google AI review fixes applied
1. Scene 1 on-screen source corrected from a wrong Oxford/Science Advances label to Source: NOAA.
2. "acrylic" removed — the Wikipedia source does not state viewport material. Scene 3 now "five viewports"; scene 5 "viewport thickness".
3. Scene 4 reworded to avoid equating the plug hatch with the viewport: "Wikipedia says the plug hatch is held in place by the water pressure above it, pushing it into the hull like a cork."
4. Scene 1 caption changed to "at 4,500 m (calculated)".
5. Title changed to include DSV Alvin.
6. "thin titanium" changed to "2-inch titanium".

## Files
| File | What it is |
| --- | --- |
| build_submarine_window.py | Build script (6 scenes, Kokoro af_heart, AI backgrounds, SPEED 1.15) |
| out_en/submarine_window.mp4 | Built video, 1080x1920, 43.8 s, 6 scenes |
| out_en/submarine_window.srt | Narration subtitles |
| out_en/submarine_window_script.md | Source check and script |
| out_en/submarine_window_review_input.json | Review input |
| out_en/review_chatgpt_submarine_window.md | ChatGPT review |
| out_en/review_google_submarine_window.md | Google AI review |
| assets/ai_submarine_window/ | 6 AI-generated moving backgrounds + generation_record.json |
