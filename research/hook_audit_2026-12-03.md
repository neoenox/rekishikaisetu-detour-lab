# Hook audit: first 3 seconds (2026-12-03)

Read-only audit of the opening of the seven public Shorts and the next four scheduled Shorts. No upload, schedule, title, description or media file was changed.

## Scope and method

- Videos: 7 public (`ocean_blue`, `clouds`, `deepsea`, `moon`, `violet`, `ninjasat`, `red_sprite`) plus the next 4 scheduled at audit time (`rainbow`, `iceberg` 2026-12-07, `blood_moon` 2026-12-09, `stars`). After the audit, rainbow was rebuilt and moved to 2026-12-11, and stars was moved to 2026-12-12.
- Source files: the canonical final MP4s in `out_en/`, the SRT first cue, and `*_scene_starts.json`.
- Frames: extracted at 0.0, 0.7, 1.4, 2.1 and 2.8 s, scaled to 270x480, and reviewed as a five-frame strip.
- Motion proxy: mean absolute error (MAE) between consecutive grayscale frames over 0-2.8 s. This measures visual change, not viewer retention.
- Public view counts: YouTube Data API `videos.list`, read on 2026-12-03 JST.
- Limits: the 6-15.5% "continued watching" figures in the pasted channel report come from YouTube Studio and were not independently re-read here. The MAE is a proxy and does not prove a retention outcome.

## Results

| Slug | Status | Views | First SRT sentence (abridged) | Sourced number in first sentence | Motion MAE (0-2.8 s) | First cut |
| --- | --- | ---: | --- | --- | ---: | ---: |
| ocean_blue | public | 43 | "You may have heard that the ocean is blue because it reflects the sky." | no | 10.11 | 4.46 s |
| clouds | public | 15 | "Clouds look white on sunny days. The same kind turns dark before rain." | no | 10.11 | 5.17 s |
| deepsea | public | 384 | "You may have heard the ocean is blue because water absorbs red light." | no | 2.89 | 4.57 s |
| moon | public | 51 | "Moon rock is grey. Yet the Moon at night looks white." | no | 6.45 | 3.70 s |
| violet | public | 15 | "Violet is in sunlight. The sky should look violet, but it looks blue." | no | 0.75 | 4.69 s |
| ninjasat | public | 13 | "Built to see X-rays, not air, it still sensed the atmosphere, lagging the Sun by one to three days." | yes (1-3 days) | 0.01 | 6.40 s |
| red_sprite | public | 146 | "Lightning doesn't only strike down. Sometimes, it flashes upward above the storm." | no | 8.50 | 5.23 s |
| rainbow | rebuilt; scheduled 12-11 | - | old: "A rainbow follows the rain..." / new: "A rainbow needs the Sun behind you. Yet the bow appears in front." | no (exception recorded) | 0.34 -> 7.41 | 4.62 s -> 1.20 s |
| iceberg | scheduled 12-07 | - | "Snow looks white. One meter down, it can look blue." | yes (one meter) | 0.01 | 3.62 s |
| blood_moon | scheduled 12-09 | - | "A total lunar eclipse often lasts an hour or longer. Yet the Moon turns red, not black." | yes (an hour) | 3.82 | 6.62 s |
| stars | scheduled 12-12 | - | "Stars appear at night. At noon, only the Sun and a blue sky." | no | 0.01 | 4.59 s |

## Findings

1. **Ten of the eleven audited videos held one shot through the first 3 seconds.** The earliest first cut was `iceberg` at 3.62 s; the rest were 3.70-6.62 s. The rebuilt rainbow is now the exception: it cuts at 1.20 s, and its first-3-second mean MAE rose from 0.34 to 7.41.
2. **Eight of eleven first sentences have no sourced number.** Only `ninjasat` (1-3 days), `iceberg` (one meter) and `blood_moon` (an hour or longer) carry one. This does not match the channel rule recorded in the project memory: "contradiction + sourced number in the first sentence".
3. **Five openings were effectively static at audit time.** `ninjasat` (0.01), `iceberg` (0.01), `stars` (0.01), `rainbow` (0.34) and `violet` (0.75) had almost no frame-to-frame change. Rainbow has since been rebuilt (7.41). `iceberg` and `stars` are flat Pillow-style diagrams; they are among the nine uploads grandfathered on 2026-11-28, so they are not a new SPEC violation, but they are the weakest visual hooks still ahead of publication.
4. **`ocean_blue` and `clouds` open with a near-identical background.** At the same timestamps the two frames differ by MAE 12.7-13.9 including different text; the wave, cloud and horizon composition is visually the same. Their within-video motion values are identical to two decimals. This is repetition across videos, not a within-Short violation.
5. **The strongest current opening is `red_sprite`** (8.50 motion, a clear contradiction, a striking red-lit cloud), followed by `moon` (6.45, clear grey-vs-white contradiction). `ninjasat` has the strongest first sentence but the weakest visual change.

## Priority fixes (smallest change first)

### P0 - DONE: `rainbow` (rebuilt 2026-12-03, now 2026-12-11)

- Old problem: static opening (0.34), no number in the first sentence, first cut at 4.62 s.
- Action taken: the old private upload was kept off the 2026-12-04 slot, the opening was rebuilt with seven distinct moving clips, and the first sentence became NOAA's checked "A rainbow needs the Sun behind you. Yet the bow appears in front."
- Result: first cut 1.20 s; first-3-second mean MAE 7.41 (cut frame MAE 27.15); duration 30.625 s; full decode exit 0. New upload `jT_c7yoGSgU` is private and scheduled for 2026-12-11 21:30 JST. The old `TtA1aMXxEIM` was deleted after the replacement processed.
- The checked NOAA text gives no count, so the no-number exception is recorded in `out_en/rainbow_script.md` rather than inventing one.

### P1 - `iceberg` (2026-12-07)

- Problem: 0.01 motion and a flat diagram, despite a good first sentence with a checked number.
- Rebuild proposal: use an AI-generated moving ice/water clip for scene 1 and cut at about 1.5 s to the existing depth diagram. The first sentence can stay ("Snow looks white. One meter down, it can look blue."). If FreeVideo is still down, `assets/ai_ice_floats/ice_floats_clip.mp4` is an existing AI-generated moving ice clip and can be recorded as a fallback; confirm it is unused inside this Short before using it.

### P2 - `stars` (now 2026-12-12)

- Problem: 0.01 motion, a flat day/night split, and no number in the first sentence.
- Rebuild proposal: open on a moving AI night-sky clip, cut at about 1.5 s to the day/night split, and move "one Sun" into the first sentence as the count. Do not invent a star count; the sources only support "one Sun" and "stars fade".
- If FreeVideo remains down, `assets/ai_star_twinkle/star_twinkle_clip.mp4` is an existing AI-generated moving star clip; record it as a fallback and check it is unused inside this Short.

## Proposed opening pattern for new builds

1. 0.0-0.8 s: the strongest single image, with the sourced number visible in the heading card.
2. 0.8-1.6 s: hard cut or strong push-in to a second image, so the first visual change happens before 2 s.
3. 1.6-3.0 s: reveal the contradiction in the two-line caption while the narration states the number.
4. Keep the existing top card / bottom caption system; the issue is timing and image choice, not the layout.

## Not changed

- No public video was re-uploaded or edited. Replacing a public Short means a new video ID and resets its public counters, so that decision needs explicit approval.
- Rainbow was the only replacement: the old private upload was deleted and the new private upload now holds the 2026-12-11 slot.
- `storm_cloud` and `dew_point` remain at 2027-03-01 pending the moving-background replacement described in the separate background-compliance task.
