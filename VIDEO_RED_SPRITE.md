# Red sprite — build and verification record (2026-12-02 JST)

Note: this file was rebuilt on 2026-12-02 after an overwrite. The evidence record below is copied
verbatim from the source-check table in `out_en/red_sprite_script.md`; nothing was re-derived.

## Working title

- "Red Lightning Shoots Upward Above Thunderstorms #Shorts" — gap/contradiction opening, no question mark. Final title to confirm at upload.

## Sources opened directly

All pages below were opened directly on 2026-12-02 and quoted wording was confirmed in the page body/text extract.

| Organization | URL | Original wording (quoted) | Claim supported | Primary or secondary |
| --- | --- | --- | --- | --- |
| NASA Scientific Visualization Studio, "Elusive Red Sprite" (SVS 11059) | https://svs.gsfc.nasa.gov/11059 | "For nearly 100 years, military and civilian pilots reported seeing ephemeral flashes above storms." / "While atmospheric scientists mostly discounted these claims, a photo taken in 1989 accidently captured on film the first image of these short-lived bursts called red sprites." / "As rain and lightning descend from thunderstorms, electrical discharges can be unleashed into Earth's ionosphere." / "Resembling long, jellyfish-like tendrils, red sprites shoot above the tops of clouds in bright red spurts and last only milliseconds." / "Astronauts aboard the International Space Station were recently lucky enough to capture one on camera." | Long-reported flashes above storms; 1989 first photo; electrical discharges unleashed into Earth's ionosphere; jellyfish-like tendrils; bright red spurts above cloud tops; milliseconds; ISS capture. | Primary — first-party NASA SVS page; not the original paper. |
| NASA, "A Midsummer Red Sprite Seen from Space" | https://www.nasa.gov/image-article/a-midsummer-red-sprite-seen-from-space/ | "NASA astronaut Matthew Dominick photographed red sprites in Earth’s upper atmosphere from the International Space Station on June 3, 2024." / "The bright red flashes ... are a less understood phenomena associated with powerful lightning events and appear high above the clouds in the mesosphere." / "Transient Luminous Events (TLEs), including red sprites, are colorful bursts of energy that appear above storms as a result of lightning activity occurring in and below storms on Earth." | ISS photo by Matthew Dominick, June 3 2024; bright red flashes; less understood; associated with powerful lightning; high above clouds in mesosphere; TLEs above storms result from lightning activity in and below storms. | Primary — first-party NASA image article; not the original paper. |
| NASA Technical Reports Server, Pasko (1996), NTRS 19980020650 | https://ntrs.nasa.gov/citations/19980020650 | "Sprites are luminous glows occurring at altitudes typically ranging from approximately 50 to 90 km." / "The lateral extent of \"unit\" sprites is typically 5-10 km and they endure for several milliseconds." | Typical altitude range ~50–90 km; milliseconds. | Secondary/supporting — PhD thesis record on NASA NTRS; not the original paper check beyond opened record/abstract. |

**We did not check the original research papers.** The Pasko NTRS record was opened and quoted from the record/abstract text; the full thesis was not reviewed as an original-paper check.

## Sources checked but not used as evidence

| URL | Result | Reason not used |
| --- | --- | --- |
| https://science.nasa.gov/science-research/heliophysics/space-weather/upper-atmosphere-phenomena/sprites/ | HTTP 404 / page not found on 2026-12-02 | Unavailable; cannot cite. |
| https://earthobservatory.nasa.gov/images/78487/elusive-red-sprites-caught-on-camera | Page body returned mostly site navigation/boilerplate in automated fetch; no usable article text extracted | Not used as evidence. SVS 11059 covers the same ISS sprite event. |
| https://eol.jsc.nasa.gov/Collections/EarthObservatory/articles/Sprites,Camera,Action!.htm | Request timed out in automated fetch | Not used. |

## Claim discipline

- **We did not check the original research papers.** The Pasko NTRS record is a thesis abstract/record we opened; we did not read the full thesis PDF as a primary research review.
- No invented opening number unless supported by an opened source. The "nearly 100 years" and "1989" lines come from SVS 11059.
- Mechanism wording must stay within opened sources. SVS says "electrical discharges can be unleashed into Earth's ionosphere." NASA article says "result of lightning activity occurring in and below storms on Earth." Pasko abstract proposes large electric field transients after cloud-to-ground charge removal causing electron heating/breakdown ionization/excitation at mesospheric altitudes. The script should avoid overclaiming a single settled textbook mechanism beyond what these sources support.
- Altitude: Pasko abstract gives "approximately 50 to 90 km"; NASA article says "mesosphere"; SVS says "above the tops of clouds ... into Earth's ionosphere." Use a careful phrased claim.
- "Nitrogen molecules get excited and glow red" — not directly quoted in the three opened sources above. Do **not** state as a checked sourced claim unless another authoritative source is opened. Replace with source-supported color/altitude wording.

## Planned script adjustments from baseline

- Keep the contradiction opening without question mark.
- Replace unsupported mechanism detail with source-supported wording: lightning activity below storms can trigger electrical discharges high above the clouds.
- Keep "50 to 90 kilometers" only if attributed carefully to Pasko/NTRS research record, or replace with "high above the clouds in the mesosphere" from NASA article. Prefer defensible phrasing.
- Replace "nitrogen molecules get excited and glow red" with "bright red flashes/tendrils" supported by NASA/SVS.
- Final scene must separate what we can say / what we cannot say yet and include "We did not check the original paper."
- Opening keyword had a question mark in the first draft; changed to "Lightning goes up".

## Build plan

- Output dir: `out_en/`
- Build script: `build_red_sprite.py`
- Assets: `assets/ai_red_sprite/` (one AI-generated background per scene; FreeVideo/MiniMax H3; check queue before submitting one job at a time; draw from the pre-vetted pool on failure and record the deviation)
- Audio: Kokoro `af_heart`, `en-us`, local ONNX/voices in `assets/tts/kokoro/`
- BGM: `assets/bgm_maou/maou_bgm_piano12.mp3` at low volume
- Overlays: Pillow heading/source/caption cards only; no vector art/photo/real footage as background
- Disclosure: AI-generated visuals + synthetic voice; music not synthetic

## Build and verification (2026-12-02 JST)

Commands, from the repo root, Python 3.12 with `PYTHONPATH=E:\yt-shorts-kit`:

```
python build_red_sprite.py --prepare-fallback
python build_red_sprite.py --generate-bg
python build_red_sprite.py --audio-check
python build_red_sprite.py
```

Output: `out_en/red_sprite.mp4`, copied to `out_en/red_sprite_fv.mp4` for the uploader's default pack path. 38.89 s, 1080x1920, 24 fps, 1.97 MB, h264 High yuv420p.

### Compliance changes made before this build

The script as drafted would have produced a non-compliant video, so it was changed first:

- **One background per scene.** The draft extracted seven frames from a single generated clip and had a "reuse one checked clip" fallback. Both violate SPEC §4 as tightened on 2026-11-29. Replaced with one serialized FreeVideo job per scene through `background_generator.generate_backgrounds`, with `check_backgrounds.assert_distinct_backgrounds` as a gate in `ensure_backgrounds()`.
- **Fallback pool.** Seven checked AI frames, one per earlier generation job: `ai_storm/bg1`, `ai_storm_v2/bg1`, `ai_lightning_thunder/bg1`, `ai_dark_sky/bg1`, `ai_cloud_float/bg1`, `ai_fog_cloud/bg1`, `ai_moon_follow/bg6`. A first candidate list failed: 12 hash-duplicate groups exist across `assets/ai_*` (for example `ai_dark_sky/bg1..bg7` are byte-identical to `ai_moon_follow/bg1..bg7`, and `ai_ninjasat_thermosphere/bg1` to `ai_dark_sky/bg1`). The seven above pass the gate with worst margin 8.58.
- **Final card got its own prompt and background** (`idx` 6 → 7), so all seven screens differ.
- **ffmpeg resolved through `detour_ffmpeg`**; the inline fallback path did not exist on this machine and raised `FFmpegNotFound`.
- **`loudnorm` moved after `amix`.** Placed before, `amix` cut the narration by half: the first complete build measured -21.2 LUFS. Corrected order gives -15.4 LUFS.
- **Safe area.** Heading moved 80 → 170 px, source line `H-120` → `H-245`, clearing the top and bottom ~10% zones.

### Background generation record

`assets/ai_red_sprite/generation_record.json`: scenes 1–6 `generated` (320x576, 4.0 s, fastest, base_steps=4, seeds 2026120201+7n). Scene 7 `fallback`: the queue reported 1 running / 7 pending, so per AGENT_TEAM.md the pool was used immediately instead of waiting. The pool now holds **AI-generated clips, not stills** (four checked clips, `assets/ai_red_sprite/fallback_pool/01..04.mp4`, sampled and gated by `--prepare-fallback`): a generation failure may only be covered by another moving AI clip. Three existing clip files turned out to be byte-identical (`ai_dark_sky/dark_sky_source_clip.mp4` ≡ `ai_moon_follow/moon_follow_reused_clip.mp4` ≡ `ai_star_twinkle/star_twinkle_clip.mp4`) and were rejected by the gate.

### Verification

| Check | Value |
| --- | --- |
| Duration | 38.92 s (30–45 s) |
| Scene lengths | 5.265 / 3.752 / 4.925 / 5.095 / 6.332 / 7.047 / 6.489 s (3–9 s) |
| Full decode | exit 0, no errors |
| Loudness | -15.3 LUFS, LRA 1.4 LU |
| Captions | two keyword lines per scene, no full sentences |
| SRT | 7 cues, timings from the narration audio; accessibility document only |
| Backgrounds | 7 moving clips, one per scene; distinctness gate passed on sample frames |
| Motion check | mean luma difference 8.59 (21.0→21.6 s) and 4.74 (30.0→30.6 s); still frames would be 0 |
| Size | 12.06 MB, 2278 kb/s |

Words: 98 (≈151 wpm including inter-scene gaps; SPEC §2 target 130–150). Recorded as a limit, not adjusted.

### Rebuild with moving backgrounds (2026-12-02, same day)

The first build used one still frame per scene. Still images as a background layer were banned on 2026-12-02 (SPEC §4), so the episode was rebuilt before any upload:

- `draw_scene_image` now draws a text-only RGBA overlay; the moving clip is composited underneath instead of a still being used as the background.
- Each scene is encoded from `assets/ai_red_sprite/clipN.mp4` (looped with `-stream_loop -1` to that scene's length) with `[bg][1:v]overlay=0:0`, then concatenated.
- The generated clips were already on disk, so no new FreeVideo job was needed. Scene 7's pool still had no clip, so it uses the checked AI-generated clip `assets/ai_lightning_thunder/lightning_source.mp4`; its sample frame passes the distinctness gate against the other six.
- `background_generator.generate_backgrounds` now keeps each scene's clip (`clipN.mp4` beside `bgN.png`), because `bgN.png` is only a gate sample and never background media.

Re-verified after the rebuild: 38.92 s, decode exit 0, -15.3 LUFS, motion measured as above.

Chat review: `out_en/review_chat_red_sprite.md` — no blocking change for the build. Upload documents are drafted at `out_en/red_sprite_description.md` (sources, limits, AI/media, credits) and `out_en/red_sprite_disclosure.md` (declaration text; still not submitted).

## Status

- Built and QC-checked with moving AI-generated backgrounds. Reviewed locally in chat; no blocking change found for the build.
- **Not uploaded.** No schedule set yet. Remaining manual items before upload: human listen-through, real-device safe-area check, thumbnail, Studio synthetic-content declaration with the text in `out_en/red_sprite_disclosure.md`.
