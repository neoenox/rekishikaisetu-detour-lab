# Soap bubble colors — build and verification record (2026-11-29)

## Result

- Title: "Soap Bubbles Get Color From Thin Films #Shorts" — no question mark. The assignment's suggested wording is used verbatim; the checked number is in the opening sentence instead of the title.
- Target publication slot: 2027-01-04 21:30 JST. Final build reviewed by parent; upload pending.
- Script: `out_en/soap_bubble_colors_script.md`. Build: `build_soap_bubble_colors.py`.
- Final file: `out_en/soap_bubble_colors_fv.mp4`.
- Description and synthetic-content wording: `out_en/soap_bubble_colors_description.md`, `out_en/soap_bubble_colors_disclosure.md`.

## Sources opened directly with `read`

| Organization | URL | Exact wording used | Role |
| --- | --- | --- | --- |
| Exploratorium (museum), Science Explorer, "See Colors in Bubbles" | https://annex.exploratorium.edu/science-explorer/bub_dome.html | "Right before it pops, the skin of a soap bubble is only one-millionth of an inch thick!" / "The colors of a soap bubble come from white light, which contains all the colors of the rainbow. When white light reflects from a soap film, some of the colors get brighter, and others disappear." / "The interference colors depend on how far the light waves have to travel before they meet up again--and that depends on the distance between the layers or the thickness of the soap film. Each color corresponds to a certain thickness of the soap film." | Primary for the museum's own published wording; secondary as research evidence — education activity, not the original paper. Opening number and closing thickness idea |
| Exploratorium (museum), "Soap Film Painting" exhibit | https://www.exploratorium.edu/exhibits/soap-film-painting | "The light reflecting from the front of the film meets up with the light reflecting from the back of the film, and the waves overlap." / "The thickness of the soap film changes as the water drains down the inside of the film." / "It's this overlapping of the light waves that creates the beautiful interference colors you see on the soap film." | Primary for the museum's own exhibit wording; secondary as research evidence. Claim 1 |
| University of Colorado Boulder, Department of Physics, Physics Undergraduate Labs, demo 6D30.20, "Interference in a Soap Film" (last updated 2026-03-27) | https://physicslabs.colorado.edu/demos/optics/interference/thin-films/interference-in-a-soap-film | "Students observe thin film interference as colored bands form in a soap film and evolve over time. The projected image shows how constructive and destructive interference between reflections from the front and back surfaces produce wavelength-dependent patterns that shift as the film thins under gravity." | Primary for the department's own demonstration description; secondary as research evidence — teaching-lab page, not the original paper. Claim 2 |
| Michigan State University, University Libraries OpenBooks, "Thin Film Interference" (OpenStaxCollege author metadata, published 2023-08-05) | https://openbooks.lib.msu.edu/collegephysics2/chapter/thin-film-interference-2 | "The brilliant colors seen in soap bubbles, oil floating on water, butterfly wings, and many optical coatings arise from thin-film interference. Unlike the colors produced by pigments, these colors are created because light waves reflected from different surfaces interfere with one another." / "As the thickness of the film changes, the wavelengths that undergo constructive interference also change, producing the shifting rainbow colors often observed in soap bubbles and oil slicks." | Primary for the MSU-hosted textbook's own wording; secondary as research evidence — adapted textbook material, not the original paper. Claim 3 |

All four URLs were opened directly with `read` on 2026-11-29 and the quoted wording was confirmed in the page body. No browser backend was substituted. Earlier attempts at `https://www.exploratorium.edu/snacks/soap-bubble-colors` (HTTP 404) and `https://hyperphysics.phy-astr.gsu.edu/hbase/optmod/thinfilm.html` (TLS certificate name mismatch; http form 404) are not cited.

**We did not check the original paper.** None of the checked pages is an original research paper. The only number spoken, one-millionth of an inch, is quoted from the Exploratorium activity; it is neither invented nor calculated by us.

## Structure

Six scenes, 95 narration words. Claim count is three: Exploratorium front/back reflections overlap (scene 2), University of Colorado Boulder colored bands shift as the film thins under gravity (scene 3), Michigan State University wavelengths strengthen at different thicknesses (scene 4). The opening states the colorless-film/shifting-color contradiction and carries the Exploratorium number in the same first sentence. Scene 5 separates **what we can say** from **what is not in the checked sources** and carries "Original paper: not checked" in its source line. Scene 6 returns to the opening idea; its closing card carries "Original paper: not checked" and "Source: Exploratorium / Colorado / Michigan State". Burned-in captions are two keyword lines per scene; `out_en/soap_bubble_colors.srt` holds the full narration for accessibility and is not uploaded as a visible track.

The suggested title is a short factual gap statement rather than the 40–55 character numbered title pattern in `SCRIPT_TEMPLATE.md` §4; the assignment's wording was used verbatim and the deviation is recorded in the script file. No 25–28 s exception was used.

## AI background and overlays

After parent review flagged the earlier reused rainbow-weather clip as a visual mismatch, one new topic-appropriate low-memory clip was generated with FlashML-org/FreeVideo (MiniMax H3) at 384x704, 6 s, six sampling steps, no refine or upscale; seed 20270104; prompt id `90ea8951-73d3-492a-9311-908659e8a671`. Queue state before submission: `(0 running, 0 pending)`, with the review Chrome session stopped to free RAM. Prompt: "vertical 9:16 extreme close-up macro cinematic shot of a single soap bubble thin film, iridescent swirling pastel bands sliding across the film, dark background, soft specular highlights, calm still camera, realistic AI-generated imagery, no text, no people, no logos". The extracted frames show an iridescent bubble close-up with no text artifacts, people or logos. All six earlier background frames from the temporary rainbow-clip reuse were replaced; the rainbow clip is no longer used. The earlier RAM-guard failure of prompt `abcc5789-fba3-4f5f-bfbc-c563eeba0925` is superseded. Heading/source cards, thin-film diagrams, arrows, labels, split panels and two-line keyword captions are overlays on those AI frames. No vector art, photo, stock image or real footage is used as the background.

## Verification

| Check | Result |
| --- | --- |
| Build count | One corrective rebuild after the parent-review background fix; the narration audio was prepared before the build and reused unchanged. The earlier pre-review build is superseded; all figures below are from the final file. |
| Narration timeline | 42.469 s; scene starts 0, 8.7753, 14.3292, 21.7406, 29.4406, 37.5733 s from `out_en/soap_bubble_colors_scene_starts.json`. Scene spans 8.775, 5.554, 7.411, 7.700, 8.133, 4.896 s — all inside 3–9 s. Closing card begins at 39.3733 s. |
| `ffprobe` | 1080x1920, 24 fps (`24/1`), h264, 1020 frames, 42.5 s container duration — inside 30–45 s |
| Full decode | `ffmpeg -v error -i out_en/soap_bubble_colors_fv.mp4 -f null -` exit 0, no decode errors |
| Loudness (ebur128) | I = -15.8 LUFS, true peak **-1.3 dBFS** (≤ -1.0 dBFS) |
| Second hook | Scene 2 starts at 8.775 s and scene 3 at 21.741 s; the scene-3 colored-band hook follows the opening at a plausible second position. This is a placement record only; the 16–24 h retention result is a parent/upload task. |
| Visual spot check | `out_en/soap_bubble_colors_qc_2s.png` shows the new AI soap-bubble background, the two-surface film overlay and the two keyword lines "No pigment" / "One millionth of an inch". `out_en/soap_bubble_colors_qc_31s.png` shows the we-can-say / not-in-sources split with "Original paper: not checked". `out_en/soap_bubble_colors_qc_40s.png` shows "Thin-film color", "Original paper: not checked", the source line and the updated closing lines "Film thickness" / "Determines color". Smartphone safe area remains a real-device check. |
| Captions | `out_en/soap_bubble_colors.srt` carries the full narration for accessibility; burned-in captions stay two keyword lines per scene; the SRT is not uploaded as a visible track |

SHA-256:

| File | SHA-256 |
| --- | --- |
| `out_en/soap_bubble_colors_fv.mp4` | `4f909db60c2c96ee1af3e59394dd6ca6c359bbfdb63458345b1319fb3dc03663` |
| `assets/ai_soap_bubble_colors/soap_bubble_colors_clip.mp4` | `30d6635e40d333caf66b742ff4cac96172acefa96a6d5d55de6dd3930ee2c9bc` |
| `out_en/soap_bubble_colors_script.md` | `4aec36c4f295436fd3319960502d2aaac9a1805b8ad9d10eab876d60dd1d58df` |
| `out_en/soap_bubble_colors_description.md` | `897867ff92ff51cbbc3c2ed5c973cb8955f77c02565dd52fcf23d5e988abf285` |
| `out_en/soap_bubble_colors_disclosure.md` | `15f3fc9bbd88e9401151859c32b771ed67fb42c5a97d73ca08f2f20fb59dadcb` |
| `build_soap_bubble_colors.py` | `9f61f203dd7e6ee5d51cc9fb16c8df52c671a137371fd3345ca8e5f9fbcb562b` |

## Gate (2026-11-29)

- Fresh review of the final corrected file: `out_en/review_google_soap_bubble_colors.md` (verdict 修正必要). Findings adjudicated: keyword-only captions, "Original paper: not checked", static AI still background and the no-question-mark hook are SPEC/style choices; the real-footage suggestion is rejected by the background-media rule. The earlier rainbow-weather background was replaced by generated soap-film frames and labels were fixed before this review. No blocking change; upload permitted.
- Upload: done; private, scheduled 2027-01-04 21:30 JST, video ID `rnhq4g-diGA`.
- Synthetic-content declaration: audio yes (Kokoro `af_heart`), visuals AI-generated FreeVideo / MiniMax H3 soap-bubble frames, music not synthetic (魔王魂). API sets `containsSyntheticMedia=True`; bsk is uninstalled, so no Studio visual check here.
- Human gates before publishing: listen through the video and check the smartphone safe area.
- Publication slot: 2027-01-04 21:30 JST. Record 16–24 h metrics after publication.
API verification: `videos.list` returned `privacyStatus=private`, `publishAt=2027-01-04T12:30:00Z`, `uploadStatus=processed`.
