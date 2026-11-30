# Moon follows you — build and verification record (2026-11-30)

## Result

- Title: **"The Moon Follows You Because It Is Far Away #Shorts"** — suggested title used verbatim, no question mark.
- Target slot: **2027-01-22 21:30 JST**. This build does **not** upload or schedule.
- File: `out_en/moon_follow_fv.mp4`. Build: `build_moon_follow.py`. Script: `out_en/moon_follow_script.md`. Description / disclosure drafts: `out_en/moon_follow_description.md`, `out_en/moon_follow_disclosure.md`. Accessibility SRT: `out_en/moon_follow.srt`.
- Narration: 90 words, local Kokoro-82M `af_heart` (`en-us`, speed 0.96). Numbers spelled out for TTS; digits appear only in captions and documents. Music: 魔王魂 "Piano 12" at 0.06 volume, not synthetic.
- Background: seven frames from an **already checked AI-generated** FreeVideo / MiniMax H3 star-field clip (`assets/ai_star_twinkle/star_twinkle_clip.mp4`), reused because the local FreeVideo queue endpoint refused the connection before a job could be submitted. Heading/source cards, Moon and tree position markers, a distance scale, arrows, small labels, the evidence-limit split and two-line keyword captions are overlays on those frames. No vector artwork, hand-drawn scenery, photo, stock image or real footage is background.

## Sources opened directly with `read`

All three URLs were opened on 2026-11-30 and every quoted passage in `out_en/moon_follow_script.md` §1 was confirmed in the page body. No URL failed.

| Organization | URL | Exact wording used | Claim | Primary / secondary |
| --- | --- | --- | --- | --- |
| NASA Science, "Five Things to Know about the Moon" (Preston Dyches, 2021-07-28) | https://science.nasa.gov/solar-system/moon/five-things-to-know-about-the-moon/ | "The Moon is farther away from Earth than people often think. A good ballpark number to remember is that the Moon is about a quarter of a million miles away (that is, 250,000 miles), or about 400 thousand kilometers." | Opening number and claim 1: about 250,000 miles / 400,000 km | Primary for NASA's own published wording; secondary for the physical claim (a public explainer, not the original paper). |
| NASA / IPAC Cool Cosmos, "Why does the Moon follow me when I move?" | https://coolcosmos.ipac.caltech.edu/ask/177-Why-does-the-Moon-follow-me-when-I-move- | "The Moon appears to follow you because it is very far away, and objects like trees and houses that you pass by are very close by comparison." / "Because the Moon is so far away, it doesn't seem to move at all (compared to you) and appears to be following you." | Scene 2: nearby trees and houses pass between the walker and the Moon; the Moon barely appears to move | Primary for Cool Cosmos's own published wording; secondary for the physical claim (an agency-affiliated explainer, not the original paper). |
| University of Nebraska-Lincoln, NAAP, "Parallax" | https://astro.unl.edu/naap/distance/parallax.html | "Parallax is the apparent shift of an object's position relative to more distant background objects caused by a change in the observer's position." / "The parallax contribution to depth perception only works for close objects. When an object is far away, the shift in position of a foreground object to the even more distant background becomes too small for the eyes and brain to register." | Scenes 4–5: parallax as a perspective effect; visible for close objects, too small for far ones | Primary university teaching page; secondary for the physical claim (course notes, not the original paper). |

**We did not check the original paper.** Original paper: not checked. No number was calculated by us: 250,000 miles and 400 thousand kilometers are quoted from the NASA page. None of the checked pages is a primary research paper.

## Structure

Six scenes, 90 narration words, at most three sourced claims: NASA Science (scene 1 and scene 3 scale, one claim), NASA / IPAC Cool Cosmos (scene 2), University of Nebraska-Lincoln NAAP (scenes 4–5). The opening states the contradiction and the checked distance in one sentence with no "you may have heard" preamble, no question mark and a silent visual contrast: a near-tree marker sweeps while the Moon marker barely moves. The second hook (the checked distance scale) starts at **10.801 s**, near the ~10 s hypothesis in `ASK_STUDIO_STRATEGY.md`; the 16–24 h retention check remains a parent/upload task. Scene 6 separates **what we can say** (distance causes the apparent following) from **what is not in checked sources** (exact personal limits). `Original paper: not checked` is in the scene-6 heading sub-line and the closing-card sub-line through the spoken "We did not check the original paper." line. The closing card starts at **31.812 s** and runs to the end. Affirmative two-line keyword captions are burned in; the full-narration SRT is for accessibility and is not uploaded as a visible subtitle track.

The recorded Ask Studio choices of 2026-11-30 are followed: unknown / inside explanation form, 30–45 s with a 32–36 s target, contrast opening, at most three sourced claims, final evidence-limit split, no-question-mark title. Deviation: the fixed suggested title has no number, so the checked distance is in the opening instead. This is recorded in the script rather than silently changing the title.

## AI background generation (one attempt, failed; checked clip reused)

- Requested prompt: "vertical 9:16 cinematic deep blue night sky, many small sharp stars, faint milky way haze, a calm dark sky with no Moon in frame, still camera, no horizon, no people, no text, no letters, no watermark, no logos, no buildings".
- Settings: one low-memory FreeVideo / MiniMax H3 job at 320x576, 4.0 s, `quality='fastest'` (one pass, 4 steps), seed 20270122.
- Result: `ytkit.freevideo.queue_state()` raised `urllib.error.URLError: <urlopen error [WinError 10061] 対象のコンピューターによって拒否されたため、接続できませんでした。>` before submission. No prompt id and no status were produced; `assets/ai_moon_follow/generation_record.json` records `queue_state: null`, `prompt_id: null`, `status: null`, `result: fallback_reused`. No second job was attempted under the one-job rule.
- **Deviation (recorded as required):** the checked, already AI-generated star-field clip `assets/ai_star_twinkle/star_twinkle_clip.mp4` (verified in the earlier star-twinkle and dark-sky builds) was copied to `assets/ai_moon_follow/moon_follow_reused_clip.mp4`. Seven frames at 0.2, 0.7, 1.2, 1.7, 2.2, 2.7 and 3.2 s were cropped to 192x344 at offset (64, 56) and scaled to 1080x1920 as `assets/ai_moon_follow/bg1-7.png`; each scene uses a different frame. Visual check: deep blue night sky with small stars, no Moon in the source frames, no people, text, logos or buildings. No vector art was substituted. Licences for FreeVideo code and MiniMax H3 weights are recorded in `SPEC.md` §5. The AI clip is a visual illustration only, not evidence for the claim; the claims come from the three named sources above.

## Build details

- Voice: local Kokoro-82M `af_heart`, Apache 2.0, speed 0.96, synthesized scene by scene; 0.2 s gaps between scenes and a 1.0 s tail. Kokoro model and voice files are in `assets/tts/kokoro/`.
- Music: 魔王魂 "Piano 12" (`assets/bgm_maou/maou_bgm_piano12.mp3`) at 0.06 volume, mixed with narration and `loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.7:attack=5:release=50:level=0`. Not synthetic; no AI arrangement or training.
- Fonts: Noto Sans JP Bold / Medium / Regular, installed on Windows.
- Assembly: ffmpeg image concat with per-scene durations from the actual audio; `scale=1080:1920,fps=24`; H.264 yuv420p video; AAC 192 kbit/s audio. An audio-only timing preflight was run before assembly. One scene-2 label was repositioned after a preflight visual check; the final MP4 was assembled from the corrected overlays. No audio or source-claim change was made after the timing preflight.
- Scene starts measured from narration: 0, 5.565, 10.801, 16.483, 22.891 and 27.144 s. Scene spans: 5.565, 5.235, 5.682, 6.409, 4.253 and 7.668 s, all inside 3–9 s.

## Verification

| Check | Result |
| --- | --- |
| `ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames -show_entries format=duration` | Exit 0; `codec_name=h264`, `width=1080`, `height=1920`, `r_frame_rate=24/1`, `nb_frames=837`, container duration 34.900 s (audio AAC, 3265 frames) |
| Full decode (`ffmpeg -v error -i out_en/moon_follow_fv.mp4 -f null -`) | Exit 0, no decode errors |
| Length rule | 34.900 s container / 34.812 s narration, inside 30–45 s and the recorded 32–36 s target |
| Loudness (ebur128) | I = -16.3 LUFS, LRA 2.0 LU, true peak **-2.9 dBFS** (≤ -1.0 dBFS) |
| Narration timing | Scene starts in `out_en/moon_follow_scene_starts.json`; SRT starts match to the ms (`out_en/moon_follow.srt`) |
| Visual spot check | `out_en/moon_follow_qc_1.png`, `_qc_7.png`, `_qc_11.png`, `_qc_18.png`, `_qc_23.png`, `_qc_29.png` and `_qc_33.png` show different AI star-field frames with heading/source cards, Moon/tree markers, arrows, the distance scale, the can-say split, two-line keyword captions and `Original paper: not checked` retained on the heading and final card through the spoken line, inside the desktop safe-area estimate. On-device smartphone check remains open. |
| Captions | Burned-in text stays two keyword lines per scene; the full-narration SRT is not uploaded as a visible subtitle track |

## SHA-256 records

| File | SHA-256 |
| --- | --- |
| `out_en/moon_follow_fv.mp4` | `d25fd306cb523550f393f247b8fd10e302af58cf64e397f0b06a75670182602d` |
| `build_moon_follow.py` | `d7f3ac66efce713b91f1c99c2849bf9d77a25387c79dd0dab3e8d6f531baeb50` |
| `out_en/moon_follow_script.md` | `fe33d3f4aa585d58a23813a3f86f564610c14f1de2aae68ac034d4a0b2593a84` |
| `out_en/moon_follow_description.md` | `61d6aa3bf3ef8696f0a875063428c3a02a3947659a4503c9636ae0439341a788` |
| `out_en/moon_follow_disclosure.md` | `886d577181c9415b09b0171ced29d8a4e6a9ad59deb08bb63b488b672dc367b2` |
| `out_en/moon_follow.srt` | `69c758cc45aba5848bcdb23d5ba35369908ca099a4df783f88b223ccf30ca7b6` |
| `out_en/moon_follow_scene_starts.json` | `d423f5c8f9cf2a9ed64c9f8ff157b96f3bfcc700d1151299ddd883ac5216881a` |
| `assets/ai_moon_follow/moon_follow_reused_clip.mp4` | `6c32cb471b396699d94e6746eddaed2b279b2402b5cc994fa438f50d7e0391d9` |
| `assets/ai_moon_follow/bg1.png` | `eed7f8773d3ec2067772032332f69ec29099ef7068675978893a9e2fd9a02b29` |
| `assets/ai_moon_follow/bg4.png` | `cc62fa87e5fef8d2adb7c7463022ef5b757e364aefe004054aba5b42e83d5c7c` |
| `assets/ai_moon_follow/bg7.png` | `e4f29cc44c27495f6bdd7a821e680b5520cc9f7344075f1cd093a0e53abe3e74` |
| `assets/ai_moon_follow/generation_record.json` | `7d10d3f72924406bb1cd96dbce2f4d3937ae0775cb5b0aa8be5da062fecfbbd9` |

## Gate (2026-11-30)

- Chat review of the final file: `out_en/review_chat_moon_follow.md` — no blocking change; upload permitted. Reviewed from local contact sheet and source table; no Google AI upload.
- Machine checks passed: 1080x1920, 24 fps, 34.900 s, full decode clean, true peak -2.9 dBFS.
- Upload: done; private, scheduled 2027-01-22 21:30 JST, video ID `5qqTWBQAMr4`.
- Synthetic-content declaration: audio yes (Kokoro `af_heart`), visuals AI-generated FreeVideo / MiniMax H3 star-field frames, music not synthetic (魔王魂). API sets `containsSyntheticMedia=True`; Studio visual checks remain waived in this environment.
- Human gates before publishing: listen through the video and check the smartphone safe area. Record 16 h / 24 h metrics after publication; tag as unknown / inside explanation, contrast opening.
- Publication slot: 2027-01-22 21:30 JST.
API verification: `videos.list` returned `privacyStatus=private`, `publishAt=2027-01-22T12:30:00Z`, `uploadStatus=uploaded`.
