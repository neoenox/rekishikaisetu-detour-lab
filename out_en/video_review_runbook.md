# Daily Google AI video review — manual runbook

Use this if the 23:55 scheduled run did not fire or stopped early.

1. Check the schedule with `schedule_view` using id `schedule-f41cef50-04c9-4313-8dc5-7d8efb9f2973`. It must be `active` and target session `session-9ecfeb26-0231-43b4-afe9-032e626974d6`.
2. bsk is uninstalled; do not start bsk sessions. Use the live Google AI review Chrome over CDP instead.
3. Run `python select_video_for_review.py` from `E:\rekishikaisetu-detour-lab`.
   - `SELECTED <path>`: continue with the browser review.
   - `NONE`: check `out_en/video_review_log.md`. If today already has a row, stop. Otherwise append a no-new-video row and stop.
   - Run `python select_video_for_review.py --explain` to print the exclusion reasons on stderr while stdout stays `SELECTED <path>` or `NONE`.
   - After changing the selector, run `python -m unittest discover -s tests -v`; all tests must pass (currently eight).
4. For a selected video, open `https://www.google.com/ai/` in the CDP browser, attach the video through the page's file input, wait for transcription, send the template prompt, and wait for the answer.
- If the review is run through `script_review_video.py`, set `REVIEW_VIDEO_CDP_PORT` (not `REVIEW_CDP_PORT`) to the live Google AI review Chrome port, e.g. `REVIEW_VIDEO_CDP_PORT=9444`. A stale `DevToolsActivePort` can otherwise send Playwright to an unrelated port such as 54759.
- bsk Studio checks are unavailable because bsk is uninstalled. Record them as not performed; do not retry bsk.
5. Save the raw answer, write `out_en/review_google_<name>.md` using the skill's record template, and apply at least one format fix. Rebuild to a separate `<name>_reviewed.mp4` and verify with `ffprobe` plus two `ffmpeg` frames.
6. Append one row to `out_en/video_review_log.md` and update `out_en/video_review_status.md` if the schedule or browser state changed.

Do not use `browser_*` tools for this flow. Do not overwrite the original video.
