# Entropy governance — task pool

Ranked by hotspot × implementation count × drift ÷ risk. Status: pending / in_progress / done / wontfix(record only).

| # | Task | Score rationale | Status |
| --- | --- | --- | --- |
| 1 | Episode build boilerplate: 35 `build_*.py` (~11.6k lines) each re-implementing Kokoro synth+WAV join, SRT/stamp, fonts/fit_text, overlay cards, scene render, final mux, length checks. Any caption/BGM/loudness change touches ~20 files. | Highest churn (every new episode), 25+ duplicate helpers, drift already visible (BGM vol 0.06 vs 0.10, alimiter on/off, 3 caption layouts). | in_progress |
| 2 | Standard implementation `short_build.py` + migrate live scripts (dew_point, storm_cloud_v2, rainbow) + classify the other ~30 as legacy | Sub-task of 1; this is the "one place to change" deliverable. | in_progress |
| 3 | Machine guard: `tests/test_build_scripts.py` — every `build_*.py` must be classified ACTIVE (imports `short_build`, no redefined helpers) or LEGACY (listed, documented); banned patterns (`def make_audio`, `NotoSansJP-VF.ttf`, `amix=inputs=2`, `loudnorm`) outside the lib fail the test. Verify by writing a violating script. | Regression prevention required by the goal. | pending |
| 4 | Background-pipeline variants: gen-A per-topic clips+tint, B1 still-PNG composite (build_ninjasat_thermosphere — **SPEC §4 violation already public**, see bugs), B2 moving-clip composite (current). Rule: builds composite `clipN.mp4`, `bgN.png` is gate sample only. | Production-incident area (background rule caused repeated rebuilds 11/28–12/03). | pending |
| 5 | Overlay/card layout drift: canonical B2 card (panel [70,110,W-70,430], captions band [0,1400,W,1660], footer y=1875) vs storm_cloud_v2 variant vs gen-A per-episode colors. Fix: one `draw_scene_overlay` in lib. | Part of 1 but independently shippable; layout change = 1 file instead of 20. | pending |
| 6 | Review-tooling duplication: `script_review.py`, `script_review_video.py`, `review_video_local.py`, `ask_studio.py` (README: unsupported/unused). Pick canonical per README; mark rest legacy. | 4 entry points for "get a review"; agents will pick wrong one. | pending |
| 7 | Frozen scripts runnable hazard: ~30 legacy `build_*.py` still execute and would produce non-compliant videos (edge-tts voice unlicensed, Pillow scenes banned, reused clips). Guard via task 3 + `LEGACY` docstring marker. | Wrong-script execution = production incident. | pending |
| 8 | `channel.toml` `[bgm].file = "../assets/bgm_maou/..."` points outside the project while every script hardcodes `ROOT/"assets"/"bgm_maou"/maou_bgm_piano12.mp3"`. Config/code drift — BGM path should come from one place. | Small but exactly the "change in one place" class of bug. | pending |
| 9 | Audio-mix drift: `volume=0.06` vs `0.10`, `alimiter` present in ~13 scripts only, `-c:v copy` vs re-encode, gap 0.2/0.10s, tail 1.0/3.0/0.6s. Standardize in lib. | Audibility/loudness consistency across the catalog. | pending |
| 10 | Output naming drift: `*_scene_starts.json` vs generic `word_timings*.json`, `<slug>_narration.wav`, `<slug>_fv.mp4` vs `<slug>.mp4`. Standardize in lib. | Agents/scripts parsing outputs must guess names. | pending |
| 13 | `build_storm_cloud.py` vs `build_storm_cloud_v2.py`: two scripts for one episode, different layouts. Keep v2 canonical (pending compliant rebuild), mark v1 legacy. | Duplicate same-concept implementations. | pending |
| 14 | Tests exist only for `upload_video.py` / `select_video_for_review.py`. Add unit tests for `short_build` pure functions (stamp, srt, wav join, length checks). | Hotspot module had zero tests. | pending |
| 11 | `upload_packs/` per-slug staging dirs vs `upload_video.py` — confirm single canonical upload path (it is `upload_video.py`; packs are byproduct). Record only. | Low. | pending |
| 12 | SPEED drift 0.88–1.06 across episodes: deliberate per-episode tuning or drift? Document decision in map; keep per-script constant. | Record only unless evidence of accident. | pending |
| 15 | Authoritative implementation map `IMPLEMENTATION_MAP.md` + links from README/AGENT_TEAM.md; agent dry-run on 3 typical requirements. | Goal deliverable. | pending |

## Bugs found (see PROGRESS.md for details)

- B1: `build_ninjasat_thermosphere.py` composites `bgN.png` stills as the background layer — violates SPEC §4 (moving AI video only, stills banned since 2026-12-02). Video `ISrTKPQfqO0` went public 2026-12-02. Needs human decision: rebuild & replace, or accept.
- B2 (candidate): `channel.toml` `[bgm].file` path `../assets/bgm_maou/...` does not resolve inside this project; scripts ignore it and hardcode `assets/bgm_maou/`. Either fix config or remove dead key.
