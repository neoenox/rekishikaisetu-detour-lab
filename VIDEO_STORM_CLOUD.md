# Storm cloud — build and verification record (2026-11-28)

## Result

- Working title: "Up to 280 km/h Inside a Supercell #Shorts" (41 chars, checked number at char 7; retitled after the 2026-11-28 competitor scan). The rejected diagram-background upload was later rebuilt and re-uploaded under the new background-media rule; see below.
- File: `out_en/storm_cloud_fv.mp4` — 27.548 s, 1080x1920, 24 fps, H.264/AAC. Background: six frames extracted from an AI-generated FreeVideo / MiniMax H3 storm-cloud clip in `assets/ai_storm/bg1-6.png`; the opening frame contains an AI-generated distant person. The earlier vector background was replaced by these AI frames; explanatory arrows, labels, heading/source cards and two-line captions remain as overlays on top.
- Script: `out_en/storm_cloud_script.md`. Build: `build_storm_cloud.py`.
- Description and declaration drafts: `out_en/storm_cloud_description.md`, `out_en/storm_cloud_disclosure.md`.
- Status: **AI-background build, uploaded as private via the YouTube Data API; publication held at 2027-03-01 21:30 JST since 2026-11-30 pending a compliant background rebuild** (video ID `C1i2N2w5wyc`, https://www.youtube.com/shorts/C1i2N2w5wyc). The original slot was 2026-12-18 21:30 JST. Rejected IDs `Np8vrifnwVI`, `peP5Kj8Bik4`, `6xYkj1YvpDA` and `XrXRVg9euD0` were deleted.
- 2026-11-30 監査で、6枚が同一クリップのフレーム（静止領域は同一）であることが判明。このアップロードは「同じ背景を使わない」条項を満たさず、準拠ビルドへ差し替える必要がある。公開は 2027-03-01 21:30 JST まで保留。FreeVideo は起動済みで別背景の生成を開始した。

## What this video tests

This is the single 25–28 s exception allowed by `ASK_STUDIO_STRATEGY.md` decision 2. The ordinary rule in `SPEC.md` §2 remains 30–45 s. It also applies the other two production decisions: an unknown / inside title pattern and a conclusion-first opening with a checked number (280 km/h from UCAR). The second change of scale is a hypothesis, not a finding about viewer drop-off.

## Sources opened

| Organization | URL | What was used |
| --- | --- | --- |
| UCAR Center for Science Education | https://scied.ucar.edu/learning-zone/storms/thunderstorms | "air zooming upward at as much as 280 kilometers (175 miles) per hour" — scenes 1 and 3 |
| NOAA / NWS JetStream, Updrafts in Action | https://www.noaa.gov/jetstream/ll-updrafts | updraft suspends rain and hail until their weight can no longer be supported — scene 4 |
| NOAA / NWS JetStream, How much water is in that cloud? | https://www.noaa.gov/jetstream/ll-h2ocontent | background only; no number used |

All three were opened directly on 2026-11-28. We did not check the original paper. No number was calculated by us.

## Verification

| Check | Result |
| --- | --- |
| Full decode (`ffmpeg -f null -`) | Exit 0, no decode errors |
| `ffprobe` / build report | 27.527 s, 1080x1920, 24 fps, h264 / aac |
| Loudness (ebur128) | I = -15.7 LUFS, true peak -1.4 dBFS, LRA 1.8 LU |
| Visual spot check | `out_en/storm_cloud_qc_ai_bg.png` extracted at 0.5 s; AI-generated storm clouds, distant person, heading card, updraft arrows and two-line keyword caption are visible and inside the desktop safe-area estimate. On-device smartphone check remains open. |
| Scene starts (from `out_en/storm_cloud_scene_starts.json`) | 0, 5.98, 8.49, 12.16, 17.64 s; closing card at 19.44 s |
| Captions | `out_en/storm_cloud.srt` holds the full narration; burned-in text stays two keyword lines per scene |

The first cut came out at 28.02 s. The narration was trimmed once (62 final words) and rebuilt to bring the file inside the 25–28 s test window. The second change of scale lands at 12.16 s rather than the hypothesised 10 s; that gap is recorded here and is not presented as a validated hook timing.

## Gate (2026-11-28)

- Fresh review of the final rebuilt file: `out_en/review_google_storm_cloud.md` (verdict 修正必要). Findings adjudicated: keyword-only captions and duplicate chapter-card text are SPEC style; the no-question-mark hook stays; the request for real timelapse is rejected because the background is AI-generated, but the 2026-11-30 audit found all six frames come from one clip with identical static regions, so the no-reuse clause is **not** satisfied; the person stays because the user requested it; UI overlap is a real-device check. A compliant replacement build and fresh review are required before the scheduled release.
- Upload: done; private, scheduled 2026-12-18 21:30 JST, video ID `C1i2N2w5wyc`. Rejected IDs `Np8vrifnwVI`, `peP5Kj8Bik4`, `6xYkj1YvpDA` and `XrXRVg9euD0` were deleted and confirmed absent.
- Studio synthetic-content declaration: audio yes (Kokoro), visuals AI-generated background frames from FreeVideo / MiniMax H3, music not synthetic.
- Human listen-through, smartphone safe-area check, and description/disclosure match against the final build: not yet done.
- Publication slot: 2026-12-18 21:30 JST, applied.
API verification: `videos.list` returned `privacyStatus=private`, `publishAt=2026-12-18T12:30:00Z`, `uploadStatus=processed` for `C1i2N2w5wyc`. Studio check on the logged-in Chrome instance `133d3412` (The Detour Lab, `UCVaaGEdA388lGHitFY9PNSw`): AI use = はい、AI を使用しました (checked), comments = オン / 管理なし / 全員 / 人気順; no change needed.
Remote description was uploaded with the final build; API read-back confirms both `small updraft arrows` and `no vector artwork is used as the background` are present.
