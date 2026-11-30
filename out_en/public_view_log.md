# Public view snapshot — 2026-11-30

Snapshot date: 2026-11-30. Source: public YouTube watch pages read directly (no API writes, no Studio access).

| Video | ID | Public title on watch page | Views | Source URL |
| --- | --- | --- | --- | --- |
| ocean blue | `SEPK3A5vXOw` | Why Is the Ocean Blue? The Real Reason #Shorts | 43 | https://www.youtube.com/watch?v=SEPK3A5vXOw |
| clouds | `pp5UjX3HSPQ` | Why Clouds Turn Dark Before Rain #Shorts | 15 | https://www.youtube.com/watch?v=pp5UjX3HSPQ |
| deep sea | `wGuQ63JNCLk` | What Really Happens in the Deepest Ocean #Shorts | 386 | https://www.youtube.com/watch?v=wGuQ63JNCLk |
| moon | `DaT8eXm58CM` | private/pending (no public page metrics; production title "Moon Rock Is Grey, Yet the Moon Looks White #Shorts", not confirmed on a public page) | private/pending | https://www.youtube.com/watch?v=DaT8eXm58CM |

The moon watch page returned only a generic YouTube shell with no title, view count, or video content, consistent with the scheduled private release at 2026-11-30 21:30 JST. No public view count is available for it yet.
Parent API recheck: `DaT8eXm58CM` still `privacyStatus=private`, `publishAt=2026-11-30T12:30:00Z`, `uploadStatus=processed`; no public count yet.
Second recheck (user request): `DaT8eXm58CM` still `privacyStatus=private`, `publishAt=2026-11-30T12:30:00Z`; no public page metrics yet.

## Comparison with the existing 2026-11-30 snapshot

Baseline: `RETENTION_PLAN.md` "Public snapshot (2026-11-30)" — ocean blue 43, clouds 15, deep sea 386.

- ocean blue `SEPK3A5vXOw`: 43 → 43, no change.
- clouds `pp5UjX3HSPQ`: 15 → 15, no change.
- deep sea `wGuQ63JNCLk`: 386 → 386, no change.
- moon `DaT8eXm58CM`: not in the baseline snapshot; still private/pending, so there is no public count to compare.

All three public counts are identical to the existing snapshot; no public view growth was observable at this reading.

## Metric limitation

Public watch pages expose the view count only. They do **not** expose average view duration, stayed-to-watch percentage, or 16/24 h retention. Those metrics require YouTube Studio/Analytics. These views are a partial signal, not a retention result; no retention conclusion should be drawn from this file.
