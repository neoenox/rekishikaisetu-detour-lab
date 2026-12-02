# Shorts draft — "1-3 Day Atmosphere Lag: 500 km X-ray CubeSat #Shorts"

Status: built draft, not declared or uploaded. Audio, captions and video exist. English-language sources only. Sources opened and read on 2026-12-02 (JST). This is news: the description must carry "Information as of 2026-12-02."

Read before writing: `SPEC.md` §3–4, `STYLE_GUIDE.md`, and the "今回採用する施策" section of `SHORTS_STRATEGY.md`. Also read `ASK_STUDIO_STRATEGY.md` (2026-11-28 and 2026-11-30 additions). Decisions not followed are recorded in section 4.

Suggested title: **1-3 Day Atmosphere Lag: 500 km X-ray CubeSat #Shorts** (52 characters, no question mark, checked number at character 1). The gap is the point: a satellite built to see X-rays ended up measuring the air. The papers themselves appeared in October; only the Ibaraki University announcement is dated 2026-12-02.

## 1. Source check

| Organization | URL | Original wording (quoted) | Claim supported | Primary or secondary |
| --- | --- | --- | --- | --- |
| Ibaraki University, "Unveiling the impact of space weather on Earth's atmosphere from satellite orbital changes" (2026-12-02, English page) | https://en.www.ibaraki.ac.jp/news/n/2026/12/02015102.html | "The NinjaSat used in this study was originally developed to observe X-rays from space and is not a satellite intended for observing 'space weather.'" / "a tendency was observed for the rate of orbital energy decline to change with a delay of approximately 1 to 3 days in response to changes in EUV intensity" / "NinjaSat is equipped with a Global Navigation Satellite System (GNSS) receiver..." / "Its orbit was a sun-synchronous orbit at an altitude of approximately 500 km with an orbital inclination of 97 degrees..." | Opening contradiction and the "one to three days" number (scene 1); receiver method (scene 2); 6U/500 km context (scene 3) | Primary for the university's own published wording; secondary for the physical claim. Not the original papers. |
| Tanaka et al., *Earth, Planets and Space* (2026-10-19) | https://link.springer.com/article/10.1186/s40623-026-02557-x | "an X-ray-astronomy 6U CubeSat orbiting at approximately 500–530 km altitude, over an 8-month period (April–November 2024)" / "correlates with independent thermospheric-density retrievals from the Swarm and GRACE-FO missions with Spearman coefficients of 0.85–0.92 (daily means)" / "the 95% confidence intervals of the estimated lag overlap across all seven wavelengths, extending from the 6-h search floor to approximately 100 h, while the central lag estimates lie at roughly 30–70 h depending on wavelength and analysis choice" | Scene 3 (platform and dates); scene 4 (two independent missions and the correlation); the caveat in scene 6 | Primary research. The English article page was opened and its abstract and results text read; the PDF was not downloaded. |
| Tanaka et al., *Scientific Reports* (2026-10-02) | https://www.nature.com/articles/s41598-026-72547-2 | "Using the GNSS receiver of the NinjaSat CubeSat (~500 km, 97° sun-synchronous), we tracked orbital altitude through solar-maximum 2024" / "The EUV-corrected residual correlates with the polar-cap (PC) index at r ≳ 0.8, PC leading or coincident with the response by up to ~3 h" / "Polar Joule heating, indexed by PC, is thus the dominant storm-time drag driver" | Scene 5 (polar-cap index and about three hours); the correlation caveat in section 5 | Primary research. The English abstract was opened and read; the full PDF was not downloaded. |

URLs and material tried but not used as evidence:

- The linked press-release PDF at `https://en.www.ibaraki.ac.jp/news/uploads/2026/12/20261202.pdf` is in Japanese. Not used as the English evidence base; the English page above carries the same claims.
- The Nature page renders the tilde in "~3 h" as `$sim$` in plain text. The wording is quoted above with the tilde restored; no value was changed.

We checked the original papers as English article pages (abstract plus visible text), not as downloaded PDFs. No number in this script was calculated by us. "One to three days" is the Ibaraki University wording; the paper's own central lag estimates and confidence interval are recorded in section 5.

## 2. Script (6 scenes, 97 words)

**Scene 1 — 0:00–0:06**

Built to see X-rays, not air, it still sensed the atmosphere, lagging the Sun by one to three days.

**Scene 2 — 0:06–0:10**

Position data did it. A navigation receiver tracked the orbit, Ibaraki University says.

**Scene 3 — 0:10–0:16**

Ninja Sat is a six-unit CubeSat about five hundred kilometers up. Data from April to November twenty twenty-four.

**Scene 4 — 0:16–0:23**

In Earth, Planets and Space, the decay correlated with two missions' density readings.

**Scene 5 — 0:23–0:31**

The polar-cap index led or coincided with the response by up to three hours, Scientific Reports says.

**Scene 6 — 0:31–0:38**

We can say the signal is there. We cannot say yet how long the lag really is.

Timing note: 97 words at 130–150 words per minute is 38.8–44.8 seconds. Final scene boundaries must be measured from the actual narration audio; the times above are targets, not measurements. The ~10 s second hook is scene 3.

## 3. On-screen keywords (two lines per scene, keywords only)

1. "Not built for air" / "1-3 day lag — Ibaraki University"
2. "Position data" / "navigation receiver — Ibaraki University"
3. "6U CubeSat; April–November 2024" / "about 500 km — Ibaraki University"
4. "Spearman 0.85-0.92" / "Swarm / GRACE-FO — Earth, Planets and Space"
5. "Polar-cap index" / "up to 3 h ahead — Scientific Reports"
6. "Can say: signal found" / "Cannot say: exact lag"

## 4. Strategy check (decisions of 2026-11-27 and 2026-11-28/30)

- [x] The opening states a contradiction and has no question mark.
- [x] The opening number appears in the quoted Ibaraki University wording. No number was invented.
- [x] Target length is 30–45 seconds and the heading has no question mark.
- [x] The opening has no "you may have heard" preamble; the contradiction and checked number are in the first sentence.
- [x] A second hook at about 10 seconds (scene 3: named 6U CubeSat and 500 km scale) is planned; its 16–24 h result must be recorded if the video is built and published. This is a hypothesis, not a proven drop-off point.
- [x] The title is a gap/unknown pattern, not a plain fact assertion: an X-ray instrument used as an atmosphere sensor.
- [x] The checked number is in the title at character 1 with the source's scope ("1-3 Day"). Title is 52 characters, no question mark.
- [x] The background uses AI-generated images only, with a perceptually different asset per scene. One frame was generated for this video; five are pre-vetted AI fallback frames after FreeVideo errors or a busy queue. No second job was submitted after a failure.
- [x] `ASK_STUDIO_STRATEGY.md` was read. The 25–28 second test was not used; 30–45 seconds (target about 38–44 s) was kept per the 2026-11-30 decision.
- [x] At most three claims, each with a named source: Ibaraki University (opening caption and scene 2), *Earth, Planets and Space* (scenes 3–4), *Scientific Reports* (scene 5). No unnamed "experts say".
- [ ] AI use is described in out_en/ninjasat_thermosphere_description.md and out_en/ninjasat_thermosphere_disclosure.md, but the YouTube synthetic-content declaration has not been made. No upload has occurred.
- [x] News date rule: "Information as of 2026-12-02." belongs in the description, with the October paper dates stated explicitly.

## 5. Remaining concerns

- The two papers were published 2026-10-02 and 2026-10-19. Only the Ibaraki University announcement is dated 2026-12-02. Do not present the result as newly measured today.
- "One to three days" is the press-release wording. The *Earth, Planets and Space* paper gives central lag estimates of roughly 30–70 hours depending on wavelength and analysis choice, and 95% confidence intervals running from the 6-hour search floor to about 100 hours. It also says "a separation into two distinct, band-specific response times is not statistically resolved". Do not claim a precisely measured delay or two separate response times.
- The polar-cap index result is a correlation, with PC leading or coincident with the orbital response. The authors interpret it as Joule heating being the dominant storm-time driver. Keep the spoken line correlational; do not upgrade it to proven causation.
- The English Ibaraki page contains translation artifacts in researcher names (for example "Hayate/Hayato Tanaka" and "Megumi/Satoshi Nozawa"). The script names no researcher; it attributes to the institution and the journals.
- The spoken "six-unit CubeSat" expands the source's "6U"; it is a terminology expansion, not a value we calculated. The 500 km figure is the paper's "approximately 500 km".
- TTS: "NinjaSat" is written "Ninja Sat" in speech; "Ibaraki" pronunciation must be checked in the generated audio; "kilometres" is spelled "kilometers"; "2024" is written "twenty twenty-four"; "GNSS", "Swarm", "GRACE-FO", "Spearman", "6U", "500 km" and "0.85-0.92" stay on screen only. "One to three days" and "up to three hours" are written as words for speech.
- The description must list the Ibaraki University English page and both journal DOIs (10.1186/s40623-026-02557-x and 10.1038/s41598-026-72547-2). Keep the "PDF not downloaded" note in the source record, not on a public frame.
- The *Scientific Reports* page is early access and states that the version will be replaced automatically by the Version of Record. Re-check r ≳ 0.8 and "up to ~3 h" after that replacement.
- The *Earth, Planets and Space* abstract gives central lag estimates of roughly 30–70 h, while its Results section reports different peak values. None of these is spoken; do not tighten the caveat without reading the full Results section.
- Background assets are chosen and built: six perceptually different AI frames in assets/ai_ninjasat_thermosphere/, one generated for this video and five pre-vetted fallback frames used after FreeVideo errors or a busy queue. See VIDEO_NINJASAT_THERMOSPHERE.md. Some fallback frames are off-topic (clouds, storm clouds); they are illustrations, not evidence.
