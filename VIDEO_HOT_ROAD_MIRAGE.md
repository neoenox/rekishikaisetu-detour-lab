# Hot road mirage — build and verification record (2026-11-29)

## Result

- Working title: **"A Dry Road Can Look Wet #Shorts"** (no question mark). Uploaded as private via the YouTube Data API on 2026-11-29 and scheduled for 2026-12-25 21:30 JST (video ID `x69JYraWKWE`, https://www.youtube.com/shorts/x69JYraWKWE).
- File: `out_en/hot_road_mirage_fv.mp4`. Build: `build_hot_road_mirage.py`. Script: `out_en/hot_road_mirage_script.md`. Description / disclosure drafts: `out_en/hot_road_mirage_description.md`, `out_en/hot_road_mirage_disclosure.md`.
- Narration: 94 words, local Kokoro-82M `af_heart` at speed 0.88. Music: 魔王魂 "Piano 12" at 0.06 volume, not synthetic.
- Background: seven frames extracted from one purpose-generated AI clip in `assets/ai_hot_road_mirage/fv_clip.mp4`. Heading/source cards, arrows, can-say / cannot-say panels and two-line keyword captions are overlays on those frames. No vector artwork, photo, stock image or real footage is background.

## Sources opened directly with `read`

| Organization | URL | Exact wording used | Claim | Primary / secondary |
| --- | --- | --- | --- | --- |
| Hong Kong Observatory, "Mirage" (25 May 2020) | https://www.hko.gov.hk/en/blog/Mirage.html | "The ground is dry and the water that appears on the road is in fact an inverted image of the sky above the hot ground surface. This phenomenon is called a mirage." | Apparent water is inverted sky; ground is dry | Secondary (official agency explainer) |
| Optical Society of America / Florida State University, "Natural Mirage" | https://osa.magnet.fsu.edu/illusions/naturalmirage.html | "Instead of continuing in its path toward the road, the light is bent up toward your eyes. You see an image of the blue sky where you would normally see the road." | Hot air near road bends skylight upward | Secondary (university-hosted optics education page) |
| Harvard University, Natural Sciences Lecture Demonstrations, "Hot Road Mirage" | https://sciencedemonstrations.fas.harvard.edu/presentations/hot-road-mirage | "light traveling through this temperature gradient is bent so much that it appears reflected" | Bent light can look reflected | Secondary (university demonstration documentation) |

All three pages were opened on 2026-11-29 and their wording confirmed in the page body. **Original paper: not checked.** None of these pages is a primary research paper. Two other candidate URLs were opened and returned 404, so they are not cited: `https://oceanservice.noaa.gov/facts/mirages.html`, `https://scied.ucar.edu/learning-zone/atmosphere/mirages`. No browser backend was substituted.

At most three sourced claims are used, one per organization. No number is spoken: the Harvard numbers describe a lab roadbed and refractive-index shift, and HKO's numbers describe a separate sea case; using them in a hook would imply a measured road temperature that these sources do not give. This exception to the source-number hook rule is recorded in `out_en/hot_road_mirage_script.md` §1.

## AI background generation

- Generator: **FreeVideo** (FlashML-org) / **MiniMax H3**, local ComfyUI at `http://127.0.0.1:8188`; one clip only. Code and weight licences are recorded in `SPEC.md` §5.
- Prompt (final regeneration): "Wide view down a long empty asphalt road on a very hot sunny day, distant horizon in the upper third, a thin smooth band of pale blue sky light shimmering just above the far road surface like an inferior mirage, dry matte asphalt in the foreground with no water, no puddle, no ripples, no droplets, no reflections close to the camera, no people, no vehicles, no text, no logos, cinematic vertical composition".
- Parent review rejected the first clip because the road looked dry but showed no visible wet-looking mirage. The clip was regenerated with the stronger prompt above. The opening card now names Hong Kong Observatory; the misleading downward "hot sun" arrow and hand-drawn water lines were removed, so the visible shimmer comes from the AI frame, not a vector overlay. Question-mark titles and full-sentence visible subtitles remain rejected; "Original paper: not checked" and two keyword lines per scene remain.
- Parent review then rejected the second clip: it showed a foreground puddle with ripples, which reads as real water rather than a distant mirage. The final regeneration therefore describes only a smooth, distant sky-reflection band near the horizon and explicitly excludes foreground water, puddles, ripples and droplets. Overlays, captions and the "Original paper: not checked" final card are unchanged.
- Low-memory settings: 384x704, 6.0 s, `quality='fast'` (one pass, six sampling steps, no refine, no upscale), seed `20261227`. Successful prompt id `3d3cbfe3-a1a5-4fab-891e-61abf989a94c`. For this final prompt, two attempts failed at the encoder RAM guard when Windows commit headroom fell to 0.03 GiB; after the failed workers exited and a competing job drained, the same settings succeeded. Earlier failures (`server_down` from competing launchers and 0.20 GiB commit headroom) were handled the same way. No vector/photo fallback was used.
- Seven frames at 0.3, 1.1, 1.9, 2.7, 3.5, 4.3 and 5.1 s were extracted at 1080x1920 into `assets/ai_hot_road_mirage/bg1-7.png` and used across six scenes plus the closing card.

## Verification

| Check | Result |
| --- | --- |
| `ffprobe` on `out_en/hot_road_mirage_fv.mp4` | Exit 0; 36.900 s, 1080x1920, 24/1 fps, h264 video / aac audio, 2,181,905 bytes |
| Full decode (`ffmpeg -v error -i … -f null -`) | Exit 0, no decode errors |
| Length rule | 36.9 s, inside 30–45 s; initial build plus four corrective rebuilds (audio peak, first visible shimmer, distant-band background, heading placement) |
| Narration timing | 94 words; scene starts 0, 3.957, 10.577, 17.401, 24.291, 27.831 s; second hook at 10.58 s (near the 10 s hypothesis, not a validated retention result); closing card from 29.831 s |
| Loudness (ebur128) | I = -16.3 LUFS, LRA 2.4 LU, true peak **-2.5 dBFS** (inside the required <= -1.0 dBFS). The first mix peaked at +1.2 dBFS; the corrective audio rebuild kept `loudnorm=I=-14:TP=-1.5:LRA=11` and added `alimiter=limit=0.7:attack=5:release=50:level=0` after it. Later visual rebuilds reused that audio path and were re-measured. |
| Visual spot check | `out_en/hot_road_mirage_qc.png` at 1 s and `out_en/hot_road_mirage_qc_s2.png` at 6 s show the smooth blue sky-reflection band at the distant horizon, dry asphalt in the foreground with no puddle or ripples, heading cards moved below the horizon so the band stays visible, and the "Source: Hong Kong Observatory" line. No sun arrow or hand-drawn water lines. `out_en/hot_road_mirage_qc_final.png` at 31 s shows "Original paper: not checked". Two-line keyword captions remain inside the desktop safe-area estimate; on-device smartphone check remains open. |
| Captions | `out_en/hot_road_mirage.srt` holds the full narration for accessibility; burned-in text stays two keyword lines per scene and is not duplicated by an uploaded subtitle track. |

SHA-256 hashes:

| File | SHA-256 |
| --- | --- |
| `out_en/hot_road_mirage_fv.mp4` | `1f855a3e803e630de61f91804344f98023b1a544220596bb7af8f8f881fddd1a` |
| `assets/ai_hot_road_mirage/fv_clip.mp4` | `d6dba0bcddfc29b37a1cedd1bd5580bf4c9f68fe8371dae0eb7a388eb90f9ddc` |
| `assets/ai_hot_road_mirage/bg1.png` | `4bbc121b710c5dddf688aea77b603c448988b79cf43b9f6785361164510b43ae` |
| `assets/ai_hot_road_mirage/bg4.png` | `851cc0875271099ca487f09b2cb4e45dc5b515999269ed7e1a1dc50c9f7238fc` |
| `assets/ai_hot_road_mirage/bg7.png` | `ac49d669d50aa19b677da9508b0a795b1b0056c123e169fa8373c2e073baf69d` |
| `build_hot_road_mirage.py` | `d34d9a403bd9060410055da9facb5ac7a3bafbc1908f75a2536643f07d49455a` |
| `out_en/hot_road_mirage_script.md` | `ba0cab6dabccb10b3a9a487998bf8062b484bb15ecdd0abd732f238d0ec46529` |
| `out_en/hot_road_mirage_description.md` | `c64eadf0eba47cf7f3216ea0fcf2cbf8bea09e646a535dfa0f75bf10ad419472` |
| `out_en/hot_road_mirage_disclosure.md` | `f435a88b888457105a00580ee02218c7336c715efbd694d40e43b7dbead7bfb3` |

## Gate (2026-11-29)

- Fresh review of the final file: `out_en/review_google_hot_road_mirage.md` (verdict 修正必要). Findings adjudicated: the reviewer alternated between wanting a visible puddle and rejecting ripples; the final AI-generated distant shimmer band is the compliant compromise under the background-media rule, and the suggestion to use real footage/photos is rejected. Keyword-only captions, "Original paper: not checked" and the no-question-mark hook are required by SPEC/SHORTS_STRATEGY. UI overlap is a real-device check. No blocking change; upload permitted.
- Upload: done; private, scheduled 2026-12-25 21:30 JST, video ID `x69JYraWKWE`.
- Synthetic-content declaration: audio yes (Kokoro), visuals AI-generated FreeVideo / MiniMax H3 background frames, music not synthetic (魔王魂).
- Studio declaration check: not performed; bsk is uninstalled. API sets `containsSyntheticMedia=True`; manual logged-in Chrome/CDP check would be required.
- Publication slot: 2026-12-25 21:30 JST.
API verification: `videos.list` returned `privacyStatus=private`, `publishAt=2026-12-25T12:30:00Z`, `uploadStatus=processed`.
