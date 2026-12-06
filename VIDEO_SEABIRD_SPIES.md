# Produced Short ? "At Least 1 in 3 Ship Sounds Heard by Northern Gannets Had No Tracking Match #Shorts"

Status: built and machine-checked 2026-12-06. Video review pending (visual review waived per environment constraints). Upload pending ? googleapiclient not available in this environment; run upload_video.py in an environment with google-api-python-client installed.

Revision after ChatGPT review: title, scene 4/5/6 wording, on-screen keywords, and source attribution were revised per review feedback. Six distinct AI-generated moving backgrounds (FreeVideo / MiniMax H3) were generated (assets/ai_seabird_spies/). Scene 4 narration shortened to fit the 9 s scene-length gate.

## Files

| File | What it is |
| --- | --- |
| build_seabird_spies.py | Build script (6 scenes, Kokoro af_heart narration, AI backgrounds, ffmpeg) |
| out_en/seabird_spies.mp4 | Built video, 1080x1920, 36.3 s, H.264 + AAC, 6 scenes |
| out_en/seabird_spies.srt | Full narration subtitles timed from actual audio |
| out_en/seabird_spies_description.md | Description and synthetic-content declaration |
| out_en/seabird_spies_script.md | Source check table, six-scene script, keyword captions, strategy check |
| out_en/seabird_spies_review_input.json | Review input (ChatGPT + Google AI) |
| out_en/review_chatgpt_seabird_spies.md | ChatGPT review record |
| out_en/review_google_seabird_spies.md | Google AI review record |
| assets/ai_seabird_spies/ | 6 AI-generated moving backgrounds (clip1-6.mp4 + bg1-6.png) + generation_record.json |

## Background generation
All 6 backgrounds generated successfully (result: success). Prompts/seeds recorded in assets/ai_seabird_spies/generation_record.json.

## Upload command (run in environment with google-api-python-client)
python upload_video.py upload seabird_spies --title "At Least 1 in 3 Ship Sounds Heard by Northern Gannets Had No Tracking Match #Shorts" --video out_en/seabird_spies.mp4 --schedule "2027-01-29 21:30"
