# Video record — 1-3 Day Atmosphere Lag: 500 km X-ray CubeSat

Status: built, not reviewed, not declared, not uploaded.

- Script: out_en/ninjasat_thermosphere_script.md
- Description: out_en/ninjasat_thermosphere_description.md
- Disclosure draft: out_en/ninjasat_thermosphere_disclosure.md
- Build script: build_ninjasat_thermosphere.py
- Sources opened 2026-12-02: Ibaraki University English press release (https://en.www.ibaraki.ac.jp/news/n/2026/12/02015102.html), Earth, Planets and Space DOI 10.1186/s40623-026-02557-x, Scientific Reports DOI 10.1038/s41598-026-72547-2. The journal PDFs were not downloaded; the press-release PDF is in Japanese and was not used.

## Build

Commands (PowerShell, PYTHONPATH=E:\yt-shorts-kit, Python 3.12):
- `python build_ninjasat_thermosphere.py --prepare-fallback`
- `python build_ninjasat_thermosphere.py --generate-bg`
- `python build_ninjasat_thermosphere.py --audio-check`
- `python build_ninjasat_thermosphere.py`

Narration: Kokoro-82M af_heart, en-us, speed 1.00, 97 words. Scene lengths: 6.401, 6.051, 7.802, 5.241, 7.033, 5.250 s. Narration duration 37.78 s; final video 37.80 s.

Backgrounds: six 1080x1920 frames in assets/ai_ninjasat_thermosphere/bg1..bg6.png. The distinctness gate passed (check_backgrounds.py: BACKGROUND_CHECK OK). generation_record.json shows one frame generated for this video (index 3), two FreeVideo jobs that returned no mp4 (indices 1 and 2), and three jobs skipped because the queue was busy (indices 4, 5, 6). Those five used unused pre-vetted AI frames from assets/ai_ninjasat_thermosphere/fallback_pool/. No second job was submitted after a failure. Several fallback frames are off-topic (clouds, sky, dew point); this is a known visual limitation, not a sourcing problem. One corrective rebuild was used to fix caption centring and fit; no further rebuild is allowed under AGENT_TEAM.md.

## Verification

| Check | Result |
|---|---|
| ffprobe video | h264, 1080x1920, 24/1 fps, 907 frames, 37.800 s — pass |
| ffmpeg decode (`-f null -`) | exit 0, no errors — pass |
| Integrated loudness | I = -16.2 LUFS, true peak -2.9 dBFS, LRA 1.2 LU — pass |
| Background distinctness | BACKGROUND_CHECK OK — pass |
| Scene lengths | all 5.24–7.80 s, within 3–9 s — pass |
| Total duration | 37.80 s, within 30–45 s — pass |
| QC frames at 2/9/14/25/29/35 s | extracted; captions fit on screen after the corrective rebuild; scenes 4 and 6 use off-topic illustrative fallback frames — pass with disclosure |
| TTS pronunciation of "Ibaraki" | not verified by listening — open |
| English chat review | completed 2026-12-02; verdict PUBLISHABLE AS DRAFT; documentation-only notes in out_en/review_chat_ninjasat_thermosphere.md |

Final video: out_en/ninjasat_thermosphere.mp4 — 1,660,881 bytes — SHA-256 6F042D9E9E3948156D8494E1282B88E4612B180BC6CD61A960B05744D8589A17

## Gate and upload

No synthetic-content declaration has been made. No upload or schedule has been set. The scheduled-upload consumption phase remains active: a resume decision and a fresh English review are required before publishing.
