# Chat-based video review — manual runbook

Use this if the 23:55 scheduled run did not fire or stopped early.

1. Check the schedule with `schedule_view` using id `schedule-f41cef50-04c9-4313-8dc5-7d8efb9f2973`. It must be `active` and target session `session-9ecfeb26-0231-43b4-afe9-032e626974d6`.
2. bsk is uninstalled. Do not start bsk sessions. Do not upload videos to Google AI; review happens in this chat to avoid upload load.
3. Run `python select_video_for_review.py` from `E:\rekishikaisetu-detour-lab`.
   - `SELECTED <path>`: continue with the in-chat review.
   - `NONE`: check `out_en/video_review_log.md`. If today already has a row, stop. Otherwise append a no-new-video row and stop.
   - Run `python select_video_for_review.py --explain` to print the exclusion reasons on stderr while stdout stays `SELECTED <path>` or `NONE`.
   - After changing the selector, run `python -m unittest discover -s tests -v`; all tests must pass (currently eight).
4. For a selected video, show the local final file in chat (`read` on the `.mp4` gives a 6-frame contact sheet) and extract key frames at about 0.5 s, middle and final card. Ask for a critical review against SPEC.md §3–4, SHORTS_STRATEGY.md and ASK_STUDIO_STRATEGY.md. Treat every finding as evidence but adjudicate style/SPEC conflicts explicitly.
- Do not run `script_review_video.py` and do not set `REVIEW_VIDEO_CDP_PORT`; Google AI upload is retired for this workflow.
- New reviews use `out_en/review_chat_<slug>.md`. Do not create `review_google_*` files for new work; existing ones are historical evidence only.
- Studio visual checks are formally waived in this environment. bsk is uninstalled, copied/existing profiles cannot expose a usable CDP endpoint, and the API `containsSyntheticMedia=True` declaration is accepted as sufficient. Record the waiver; do not retry bsk or force a browser restart.
5. Save the chat verdict and adjudication as `out_en/review_chat_<name>.md`, then apply at least one format fix if needed. Rebuild once and verify with ffmpeg decode and loudness checks.
6. Append one row to `out_en/video_review_log.md` and update `out_en/video_review_status.md` if the schedule or browser state changed.

Do not overwrite the original video. Do not upload review copies to external AI services.
