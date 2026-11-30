# The Detour Lab — English edition

An independent English-language explainer channel. This is a separate project from the Japanese channel "寄り道ラボ" (`E:\rekishikaisetu-honnoji`). It has its own directory, assets, voice, and build scripts. No file in the Japanese project is modified by this work.

Build scripts use `detour_ffmpeg.py`, which resolves ffmpeg through `ytkit.ffmpeg_tools` in `E:\yt-shorts-kit`. The voice (Kokoro / Piper) and subtitle text stay local to this project.

## Script review

`script_review.py` sends a script to ChatGPT and Google AI (`www.google.com/ai`) in parallel through the shared `ytkit.review` package. The default input is `SAMPLE_SCRIPT.md`; `--path` selects another file.

```
python script_review.py ocean_blue                 # both targets, in parallel
python script_review.py ocean_blue --target chatgpt
python script_review.py ocean_blue --path draft.md --dry-run
```

Sign in to both sites in the review Chrome first. `REVIEW_CDP_PORT` sets the CDP port (default 9222). Replies are saved as `out_en/review_<target>_<slug>.md`. Google AI takes one to three minutes to finish.

The markdown adapter turns each `##` heading into one scene and leaves the claims list empty. For a real script review, pass a JSON file with `scenes` and `claims` and add `--adapter honnoji_json`; see `out_en/violet_review_input.json`. Use Python 3.12 with `PYTHONPATH=E:\yt-shorts-kit` (playwright is installed there).

The sample script is a production note, not narration. Both reviewers flagged this; use a real narration script before acting on their comments.

To review a finished video in Google AI, use the project-local prompt. It sends the English-channel rules in `AI_REVIEW_PROMPT.md` and, with `--script`, the source table and script text for claim-by-claim comparison. `script_review_video.py` sends the shared prompt meant for the Japanese channel and is not used for this gate.

```
python review_video_local.py out_en/storm_cloud_fv.mp4 --slug storm_cloud --script out_en/storm_cloud_script.md
python review_video_local.py out_en/storm_cloud_fv.mp4 --dry-run
```

The reply is saved as `out_en/review_google_video_<slug>_local.md`. Uploading takes a few minutes. The final fact/source check stays manual: open the URLs listed in the script and compare them with the quoted wording.

To ask YouTube Studio's Ask Studio about this channel, use the Chrome profile signed in to **The Detour Lab** and a dedicated bsk session. Confirm the Studio URL contains `UCVaaGEdA388lGHitFY9PNSw` before asking; another Chrome here is signed in to 寄り道ラボ.

```
bsk session start --scope detour-studio2 --browser <instance-id> --agent-name DetourLab --name "Ask Studio"
bsk open "https://studio.youtube.com/" --scope detour-studio2
```

Click `Ask Studio`, type the question in the `質問する` box, click `送信`, wait for the answer, then save it with `bsk observe --json`. The 2026-11-28 run asked eight questions; raw replies are in `out_en/ask_studio_*_raw.txt` and the decisions are in `ASK_STUDIO_STRATEGY.md`.

`ask_studio.py` does not work with the installed `ytkit.review` (no `studio` subcommand; argparse rejects it). Do not use it until that subcommand is implemented.

## Video upload

`upload_video.py` uploads with the YouTube Data API (`videos.insert`) instead of browser automation. It sets the title, description, tags, Education category, English language, `containsSyntheticMedia=true`, and not made for kids. The authenticated channel is checked against `channel.toml` before every upload.

```
python upload_video.py auth
python upload_video.py whoami
python upload_video.py upload moon --title "Why the Moon looks white #Shorts" --dry-run
python upload_video.py upload moon --title "Why the Moon looks white #Shorts" --schedule "2026-11-30 21:30"
```

`auth` saves a local OAuth token. Set `YOUTUBE_CLIENT_SECRET` to the OAuth client JSON; the token path defaults to `secrets/youtube_token.json` and is gitignored. `upload` saves the video as private by default; `--schedule` (JST) keeps it private until the given time, and `--publish` publishes immediately. Successful uploads are recorded in `out_en/upload_ids.json`; `--replace` is required for a second upload with the same slug.

The API cannot set comment moderation, and the SRT stays an accessibility document rather than a caption track (SPEC §2). A description containing `[VIDEO URL]` is rejected. A resumable upload costs about 1,600 API quota units.

## Daily Google AI video review (23:55 JST)

A scheduled task selects one unreviewed finished video made that day and asks Google AI Mode for a critical format review. `select_video_for_review.py` prints `SELECTED <path>` or `NONE`; it ignores scene clips, derived `*_reviewed.mp4` files, and videos already logged or reviewed that day. The browser work uses bsk only, as described in the personal skill `google-ai-video-review-bsk`. Each run writes a detailed record as `out_en/review_google_<name>.md` and appends one row to `out_en/video_review_log.md`.

The first run reviewed an early build; its findings are in `out_en/review_google_moon.md` and produced the intermediate `out_en/moon_fv_reviewed.mp4`. The canonical upload source `out_en/moon_fv.mp4` was reviewed again on 2026-11-27 and recorded in `out_en/review_google_moon_fv.md`; its adjudication and scheduled upload are in `VIDEO_MOON.md`. Current schedule state is in `out_en/video_review_status.md`. Manual recovery steps are in `out_en/video_review_runbook.md`.

## What this project is

The Detour Lab makes short, source-based explainers for English speakers. Each video starts with something you think you know, checks it against real sources, and ends by separating **what we can say** from **what we cannot say yet**.

The voice is plain and careful:

- Short sentences. One idea per sentence.
- No facts without a source. If a number is uncertain, say so.
- No made-up stories, no invented quotes, no invented dates.
- "We checked" means a source was actually opened and read.

## Before writing the next script

Read `SPEC.md` §3–4, `SHORTS_STRATEGY.md`, and `ASK_STUDIO_STRATEGY.md`, then copy `SCRIPT_TEMPLATE.md`. The strategy files record the daily competitor scan and the 2026-11-28 Ask Studio decisions. The template turns them into a source check, a strategy check, and a place to record any decision that was not followed. `COMPETITOR_RESEARCH.md` holds the channel data behind those decisions.

## Files

| File | What it is |
| --- | --- |
| `SPEC.md` | Specification: format, evidence rules, upload settings, voice licenses, open decisions |
| `channel.toml` | Channel name, tagline, about text, voice and credit settings |
| `ABOUT.md` | Full channel description, ready to paste into YouTube |
| `DESCRIPTION_TEMPLATE.md` | Template for the bottom of every video description |
| `STYLE_GUIDE.md` | Plain-English writing rules and the Japanese-to-English term table |
| `SAMPLE_SCRIPT.md` | One sample script, in English, with sources |
| `SCRIPT_TEMPLATE.md` | Blank script template with the strategy check for each new episode |
| `SHORTS_STRATEGY.md` | Decisions from the daily competitor scan and the reasons for them |
| `ASK_STUDIO_STRATEGY.md` | Decisions from the 2026-11-28 Ask Studio questions, with links to the raw replies |
| `AI_REVIEW_PROMPT.md` | Scrutinised English-channel review prompt and the findings behind it |
| `review_video_local.py` | Sends the project-local English review prompt (optionally with script/source quotes) to Google AI |
| `COMPETITOR_RESEARCH.md` | Channel data collected by the daily 23:30 scan |
| `VIDEO_OCEAN_BLUE.md` | Result and verification record for the first Short |
| `VIDEO_SUNSET.md` | Result and verification record for the second Short |
| `VIDEO_CLOUDS.md` | Result and verification record for the third Short |
| `VIDEO_DEEP_SEA.md` | Result and verification record for the fourth Short |
| `RETENTION_PLAN.md` | Viewer-retention plan and its current blockers |
| `TRENDS.md` | Trend scan and how it maps to the channel |
| `VIDEO_RAINBOW.md` | Result and verification record for the fifth Short |
| `VIDEO_VIOLET.md` | Result and verification record for the sixth Short |
| `VIDEO_MOON.md` | Result and verification record for the seventh Short |
| `build_moon.py` | Build script for the seventh Short (moon) |
| `build_storm_cloud.py` | Build script for the 25–28 s Ask Studio format test (storm cloud) |
| `VIDEO_STORM_CLOUD.md` | Build and verification record for the storm-cloud Short; uploaded as private for 2026-12-18 21:30 JST |
| `upload_video.py` | Upload entry point using the YouTube Data API |

## Overnight build session (2026-11-26 18:00 → 2026-11-27 06:00 JST)

Seven finished Shorts exist in total. Video 6 (violet) was rebuilt with a new sky background after a strict AI review flagged the ocean footage as a theme mismatch. Video 7 (moon) was researched, scripted, built with a new grey-cratered moon clip, and QC-checked (34.96 s, full decode exit 0, -15.6 LUFS / -1.4 dBTP). Video 8 (stars) reached the script stage (`out_en/stars_script.md`) but was not built before the window closed.
| `build_rainbow.py` | Build script for the fifth Short (rainbow) |
| `build_sunset.py` | Build script for the second Short (sunset red sky) |
| `PREPUBLICATION_REVIEW.md` | Pre-publication review and response status |
| `GOOGLE_AI_REVIEW.md` | Google AI Mode video review and how its findings were assessed |
| `PUBLISHING_STRATEGY.md` | Posting cadence, timing, and the full team's reasoning |
| `build_fv.py` | Build script for the final video (FreeVideo background) |
| `build_short_kokoro.py` | Build script for the Kokoro narration (drawn-diagram background) |
| `build_short_kokoro_high.py` | High-pitch voice experiment (bf_alice) |
| `build_short_piper.py` | Earlier Piper-voice build script |
| `build_short.py` | Original edge-tts build script (voice license unconfirmed) |
| `out_en/ocean_blue_fv.mp4` | Final Short (27.0 s, Kokoro af_heart, FreeVideo background) |
| `assets/tts/kokoro/` | Kokoro model and voices, Apache 2.0, with MANIFEST.json |
| `assets/tts/en_US-kristin-medium.onnx` | Piper voice model, public domain |
| `assets/bgm_maou/maou_bgm_piano12.mp3` | BGM, 魔王魂, commercial use OK |
| `assets/ocean2500/fv/clip1-4.mp4` | FreeVideo clips used in the final video |

## YouTube channel

- Channel ID: `UCVaaGEdA388lGHitFY9PNSw`
- Public URL: https://www.youtube.com/channel/UCVaaGEdA388lGHitFY9PNSw
- Display name changed to `The Detour Lab` on 2026-11-25 with bsk. Verified on the public page.
- Handle remains `@detour-lab`. `@thedetourlab` was already taken, so the name change was published while keeping the handle.
- Channel description set from `ABOUT.md` on 2026-11-25, shortened to fit YouTube's 1000-character limit.

## Branding images

- `assets/branding/profile.png` — 800x800 avatar. Deep navy background with a blue detour path and a small marker.
- `assets/branding/banner.png` — 2048x1152 channel banner. Deep navy map with a blue winding road; no text.
- Both were generated with FreeVideo 0.6.10 / MiniMax H3 Image on 2026-11-25. Prompts are recorded in the build note from that task. They are AI-generated images and are covered by the channel's synthetic-content disclosure.
- Both were uploaded to YouTube Studio with bsk on 2026-11-25 and verified on the public channel page. bsk's own upload command was refused by the browser, so the image bytes were staged into the page with `bsk evaluate` and applied to the file inputs there.

## Publication status

- Cadence is three Shorts per week (Mon/Wed/Fri) at 21:30 JST; see `PUBLISHING_STRATEGY.md`. Revise after two weeks of analytics.
- Launch burst (publish times verified with the Data API on 2026-11-28): ocean blue went public 2026-11-25 21:30 JST; clouds 2026-11-27 00:00 JST (`pp5UjX3HSPQ`); deep sea 2026-11-28 00:00 JST (`wGuQ63JNCLk`). The original 21:30 burst note did not match the API for clouds and deep sea.
- The deep-sea video was rebuilt with new dark-ocean clips after the user reported that the reused bright coral footage was unconvincing. The API now reports `wGuQ63JNCLk` as public, so the older note that this ID "remains private" is stale. The rebuilt private copy's ID is not recorded in `out_en/upload_ids.json`.
- Moon (#7) was uploaded with the YouTube Data API on 2026-11-27 and is private with a 2026-11-30 21:30 JST release: https://www.youtube.com/shorts/DaT8eXm58CM
- Violet (#6) was uploaded with the YouTube Data API on 2026-11-27 and is private with a 2026-12-02 21:30 JST release: https://www.youtube.com/shorts/RradsxaW6fc
- Rainbow (#5) was scheduled with the YouTube Data API on 2026-11-27 and is private with a 2026-12-04 21:30 JST release: https://www.youtube.com/shorts/TtA1aMXxEIM
- Iceberg (#9) was uploaded with the YouTube Data API on 2026-11-28 and is private with a 2026-12-07 21:30 JST release: https://www.youtube.com/shorts/ciYJDDBXXGk
- Blood moon (#10) was uploaded with the YouTube Data API on 2026-11-28 and is private with a 2026-12-09 21:30 JST release: https://www.youtube.com/shorts/Pliu8dKOB6I
- Stars (#11) was uploaded with the YouTube Data API on 2026-11-28 and is private with a 2026-12-11 21:30 JST release: https://www.youtube.com/shorts/DhnegOx_XKM
- Glass (#12) was uploaded with the YouTube Data API on 2026-11-28 and is private with a 2026-12-14 21:30 JST release: https://www.youtube.com/shorts/GKR0j0dyo18
- Straw (#13) was uploaded with the YouTube Data API on 2026-11-28 and is private with a 2026-12-16 21:30 JST release: https://www.youtube.com/shorts/6sJnvYdmrBs
- Storm cloud (#14) was rebuilt with an AI-generated background and explanatory overlays restored, then uploaded with the YouTube Data API on 2026-11-28. It is private with a 2026-12-18 21:30 JST release: https://www.youtube.com/shorts/C1i2N2w5wyc
- Ice floats (#15) was uploaded with the YouTube Data API on 2026-11-29 and is private with a 2026-12-21 21:30 JST release: https://www.youtube.com/shorts/1o9XS-zc69E
- Lightning and thunder (#16) was uploaded with the YouTube Data API on 2026-11-29 and is private with a 2026-12-23 21:30 JST release: https://www.youtube.com/shorts/pM_lwGot83c
- Hot road mirage (#17) was uploaded with the YouTube Data API on 2026-11-29 and is private with a 2026-12-25 21:30 JST release: https://www.youtube.com/shorts/x69JYraWKWE
- Rainbow order (#18) was uploaded with the YouTube Data API on 2026-11-29 and is private with a 2026-12-28 21:30 JST release: https://www.youtube.com/shorts/xwu1pbOtZ6U
- Mirror flip (#19) was uploaded with the YouTube Data API on 2026-11-29 and is private with a 2026-12-30 21:30 JST release: https://www.youtube.com/shorts/KK4YRyjao7k
- Fog cloud (#20) was uploaded with the YouTube Data API on 2026-11-29 and is private with a 2027-01-01 21:30 JST release: https://www.youtube.com/shorts/FLRw2FsLUmA
- Soap bubble colors (#21) was uploaded with the YouTube Data API on 2026-11-30 and is private with a 2027-01-04 21:30 JST release: https://www.youtube.com/shorts/rnhq4g-diGA
- Star twinkle (#22) was uploaded with the YouTube Data API on 2026-11-30 and is private with a 2027-01-06 21:30 JST release: https://www.youtube.com/shorts/8OqtB65xKQI
- Shadow sharpness (#23) was uploaded with the YouTube Data API on 2026-11-30 and is private with a 2027-01-08 21:30 JST release: https://www.youtube.com/shorts/XcFdmYRyAJg
- Dew point (#24) was uploaded with the YouTube Data API on 2026-11-30 and is private with a 2027-01-11 21:30 JST release: https://www.youtube.com/shorts/cMay7_cKSvI
- Sound in water (#25) was uploaded with the YouTube Data API on 2026-11-30 and is private with a 2027-01-13 21:30 JST release: https://www.youtube.com/shorts/3lhMT4G0qss
- Dark sky (#26) was uploaded with the YouTube Data API on 2026-11-30 and is private with a 2027-01-15 21:30 JST release: https://www.youtube.com/shorts/FqN4Dqo-dng
- As of 2026-11-30 there are 25 canonical Shorts on YouTube: 21 scheduled private plus four launch uploads (three public, one private).
- The first Short is scheduled for 2026-11-25 21:30 JST: https://youtube.com/shorts/SEPK3A5vXOw?feature=share
- Title: "Why Is the Ocean Blue? The Real Reason #Shorts"
- Uploaded with bsk; AI use declared as yes (audio and visual), made-for-kids and paid promotion declared no.
- The on-screen captions were changed from full narration sentences to two keyword lines before upload. The old file is kept as `out_en/ocean_blue_fv_before_caption_fix.mp4`.

## Not done yet

Manual items for the twenty-one scheduled Shorts (moon 11/30 through dark sky 2027-01-15; all private at 21:30 JST):

- Full listen-through of the narration by a person
- Smartphone safe-area check on a real device
- Thumbnail design (auto-generated thumbnails are currently enabled)
- Glass source pages were re-opened directly; original papers behind them were not checked.
- One hand-drawn thumbnail prototype exists at `out_en/thumbnail_moon_proto.png`; it has not been applied to any video.
- Studio visual checks were done for the first nine Shorts. For the twelve later IDs (`1o9XS-zc69E`, `pM_lwGot83c`, `x69JYraWKWE`, `xwu1pbOtZ6U`, `KK4YRyjao7k`, `FLRw2FsLUmA`, `rnhq4g-diGA`, `8OqtB65xKQI`, `XcFdmYRyAJg`, `cMay7_cKSvI`, `3lhMT4G0qss`, `FqN4Dqo-dng`) they remain unperformed: bsk is uninstalled, and restarting the logged-in Chrome with a CDP port did not expose an endpoint. The API sets `containsSyntheticMedia=True`; a working logged-in Chrome/CDP check is needed before treating the Studio settings as visually verified.
- Storm-cloud uses AI-generated FreeVideo / MiniMax H3 imagery as the background; arrows, labels and captions are overlays, not the background. Rejected IDs `Np8vrifnwVI`, `peP5Kj8Bik4`, `6xYkj1YvpDA` and `XrXRVg9euD0` were deleted.

## Naming

- Display name: **The Detour Lab**
- Suggested handle: `@thedetourlab` (availability must be checked in YouTube)
- Meaning: a "detour" is the small side road you take when you follow a curiosity. It keeps the spirit of the Japanese name without using Japanese words.
