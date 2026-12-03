# Video review status

Status checked: 2026-11-30 JST.

- Schedule: `schedule-f41cef50-04c9-4313-8dc5-7d8efb9f2973`
- Recurrence: `DTSTART;TZID=Asia/Tokyo:20261127T235500`, `RRULE:FREQ=DAILY;INTERVAL=1`
- Target session: `session-9ecfeb26-0231-43b4-afe9-032e626974d6` (matches this session's `DSH_SESSION_ID`)
- State: active
- Selection helper: `select_video_for_review.py`; latest output was `NONE`
- Selector checks: eleven unit tests pass; `--explain` prints exclusion reasons on stderr
- Audit fixes: exact filename matching in the log, raw/date-suffixed record dedup, created-or-rewritten date, newest-first ordering with `_fv` tie-break
- Manual recovery: `out_en/video_review_runbook.md`
- Log rows as of 2026-11-30: twenty-three (twenty Google-AI-era rows plus moon follow, polar water, cloud float chat reviews)
- Review flow: in-chat critical review of local frames/contact sheet; Google AI upload is retired. Studio visual checks are waived because bsk is uninstalled and the logged-in Chrome cannot expose a CDP endpoint; API `containsSyntheticMedia=True` is accepted as sufficient.
- Historical bsk check on 2026-11-27 was OK; bsk is now uninstalled and must not be used again.
- Last completed review: [review_chat_ninjasat_thermosphere.md](review_chat_ninjasat_thermosphere.md) for `ninjasat_thermosphere.mp4` on 2026-12-02 (PUBLISHABLE AS DRAFT; no further rebuild). Previous: [review_chat_cloud_float.md](review_chat_cloud_float.md) for `cloud_float_fv.mp4`; moon follow and polar water were also reviewed in chat on 2026-11-30 (all no blocking change)
- Upload source / scheduled videos: moon 11/30 `DaT8eXm58CM`; violet 12/2 `RradsxaW6fc`; rainbow 12/11 `jT_c7yoGSgU` (rebuilt); iceberg 12/7 `ciYJDDBXXGk`; blood moon 12/9 `Pliu8dKOB6I`; stars 12/12 `DhnegOx_XKM`; glass 12/14 `GKR0j0dyo18`; straw 12/16 `6sJnvYdmrBs`; storm cloud 12/18 `C1i2N2w5wyc`; ice floats 12/21 `1o9XS-zc69E`; lightning thunder 12/23 `pM_lwGot83c`; hot road mirage 12/25 `x69JYraWKWE`; rainbow order 12/28 `xwu1pbOtZ6U`; mirror flip 12/30 `KK4YRyjao7k`; fog cloud 2027/1/1 `FLRw2FsLUmA`; soap bubbles 2027/1/4 `rnhq4g-diGA`; star twinkle 2027/1/6 `8OqtB65xKQI`; shadow sharpness 2027/1/8 `XcFdmYRyAJg`; dew point 2027/1/11 `cMay7_cKSvI`; sound in water 2027/1/13 `3lhMT4G0qss`; dark sky 2027/1/15 `FqN4Dqo-dng`; sunset 2027/1/18 `TIZC-zpz4Xc`; cloud float 2027/1/20 `LpS9M3IPxJI`; moon follow 2027/1/22 `5qqTWBQAMr4`; polar water 2027/1/25 `d6x_LoShMPc`. All private at 21:30 JST. Seven videos are public as of 2026-12-03; `moon_fv_reviewed.mp4` is an intermediate export.
- Run log: [video_review_log.md](video_review_log.md)

Known caveats: bsk is uninstalled, so Studio visual checks are not performed by this routine. The opening line was not changed to a question because `SPEC.md` §3 forbids it. In-video AI/licence labels were not added; upload settings and description already declare synthetic media.
