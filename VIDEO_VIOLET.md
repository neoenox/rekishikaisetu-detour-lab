# Produced Short — "Why isn't the sky violet?"

Status: uploaded as private via the YouTube Data API on 2026-11-27, scheduled for 2026-12-02 21:30 JST (video ID `RradsxaW6fc`, https://www.youtube.com/shorts/RradsxaW6fc). Sixth video for the channel.

Files: `build_violet.py`, `out_en/violet_fv.mp4`, `out_en/violet_script.md`, `out_en/violet.srt`, `out_en/violet_scene_starts.json`, `out_en/violet_description.md`, `out_en/violet_disclosure.md`.

Sources: NASA Space Place, JMA FAQ, Hong Kong Observatory. All secondary explainer pages; original papers not checked. NOAA JetStream was used only as corroboration and is not named in the script.

Script review: ChatGPT and Google AI both judged the script "修正必要", not "作り直し", through `script_review.py` with the `honnoji_json` adapter. Accepted fixes are in `out_en/violet_script.md`: HKO wording, "how much each part adds", and "favor" spelling. Replies: `out_en/review_chatgpt_violet_json.md`, `out_en/review_google_violet_json.md`.

Build: first build 31.999 s; rebuilt 2026-11-27 at 31.957 s, 1080x1920 24 fps H.264 + AAC, full decode exit 0. The first build used bright ocean footage; a strict Google AI video review flagged the background/theme mismatch, so `build_violet.py` now uses the new sky clip in `assets/ocean2500/sky/clip1.mp4`. The 2026-11-27 rebuild splits scene 5's heading card and caption strip at 23.094 s and 29.054 s; `out_en/violet_narration.wav` and `out_en/violet_scene_starts.json` are the source of truth and were reused, verified byte-identical to the shipped originals (narration SHA-256 `e05e2f834c2380294f582a66e45dea529d60d356f36a84ec21b567622687242a`, scene-5 WAV SHA-256 `8a55b5f2d8b7e8558184b9d034caaa3ca5595c79315abb42cac18c3d0cc0e4ed`, scene starts `[0.0, 4.693, 8.329, 12.22, 18.414]` unchanged). An intermediate rebuild that re-synthesised TTS changed the narration bytes and was discarded; `build_violet.py` now loads the existing narration before ever calling `make_audio()`.

Video review (strict prompt, `out_en/review_google_violet_strict.md`): result "修正必要".

| Finding | Decision |
| --- | --- |
| Narration clear, no audio glitches | Accepted |
| Text fits inside panels, no overlap | Accepted |
| No people or artificial objects in background | Accepted |
| "Original paper: not checked" looks like a production note on screen | Keep. SPEC section 4 requires it, and all five earlier videos use it |
| "JMA / HKO" abbreviations unexplained | Keep in the label; full organization names are spoken in scenes 4 and 5 |
| Last caption block static while narration continues | Adopted and implemented 2026-11-27: both the heading card and caption strip change at 23.094 s and 29.054 s; narration untouched |
| Same text duplicated in heading panel and caption strip | Defer. Same layout in all six videos; changing one would break the series |
| Original papers should be checked and the note removed | Defer. Requires opening primary research, not available now |
| Opening hook is weak | Defer. The project rule explicitly forbids opening with a question; a purple-sky image was suggested as an alternative |
| Same sky image for 31 seconds while the subject changes | Keep for now. One new sky clip was generated; more would require another generation cycle |
| UI overlap | Already checked on a real device for earlier videos; no change |

Caption timing deviation (documented per the assignment): the accepted fix asked for 0:23 and 0:29, but the last TTS scene starts at 18.414 s and has no scene boundary there. The nearest narration boundaries are natural silence gaps: 23.094 s (end of "…less sensitive to violet than blue", silence to 23.594 s) and 29.054 s (end of silence at 28.474–29.054 s, just before "Violet in, blue out"). Deviations are +0.094 s and +0.054 s. Captions at 23.094 s are "Each part's share / Still unknown"; at 29.054 s, "Violet in / Blue out". Each strip has two keyword-only lines and no full narration sentence (SPEC §2). Verified on decoded frames at 22.90/23.20/28.90/29.20 s.

Pre-upload gate (2026-11-27): fresh review of the rebuilt `out_en/violet_fv.mp4` saved as `out_en/review_google_video_violet_fv.md` (verdict "修正必要"). The earlier top-card mismatch is resolved. Remaining findings adjudicated: keyword-only captions need not mirror full narration per SPEC §2; "Original paper: not checked" stays per SPEC §4; static sky footage and UI overlap are deferred/manual checks, not blockers. **Upload permitted**; no blocking change.

Not performed: human listen-through of this video and real-device safe-area check.
API verification: `videos.list` returned `privacyStatus=private`, `publishAt=2026-12-02T12:30:00Z`, `uploadStatus=uploaded`. The video ID is recorded in `out_en/upload_ids.json`. Studio verification (2026-11-27): AI use = はい; comments = 標準.
