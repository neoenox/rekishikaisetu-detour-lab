# Produced Short — "Clear Glass Does Not Mean Light Passes Unchanged #Shorts"

Status: built and machine-checked 2026-11-28, revised after review and re-reviewed the same day, uploaded as private via the YouTube Data API and scheduled for 2026-12-14 21:30 JST (video ID `GKR0j0dyo18`, https://www.youtube.com/shorts/GKR0j0dyo18).

## Review fixes applied (2026-11-28)

1. Evidence-scope wording: scene 5 no longer implies the reflected share is scientifically unknown. Spoken line: "The reflected share is not covered by our checked sources." Caption: "Reflected share: not in sources". No Fresnel number or any other number was added.
2. On-screen "Not unchanged" was replaced everywhere with "Light still changes" (scene 1 and the closing card); no question mark was added.
3. The yellow "part reflected" label was moved from `(90, 600)` to `(250, 550)` in scene 1, and the same label on the closing card was placed at `(230, 570)`; both now sit clear of the white arrows. The misleading split-bar diagram in scene 5 was replaced by a source-document icon labelled "not in sources".
4. At **29.0 s** scene 5 cuts to a closing card — "Clear glass" / "Light still changes" / "Source: Penn State / Corning" — that returns to the opening idea and holds to the end.

Only scene 5 narration was re-synthesized; `glass_scene1.wav` … `glass_scene4.wav` are byte-identical to the first build (timestamps 16:17–16:18 versus 16:22:59 for `glass_scene5.wav`). All five diagram PNGs were redrawn from the same unchanged drawing code; the new closing card is `glass_overlay5b.png`.

## Files

| File | What it is |
| --- | --- |
| `build_glass.py` | Single build script: reused scenes 1-4, re-synthesized scene 5, Pillow diagrams, ffmpeg assembly, BGM, SRT |
| `out_en/glass_fv.mp4` | Canonical revised video: 1080x1920, 24 fps, 34.30 s, H.264 + AAC |
| `out_en/glass_script.md` | Final script: source check, five scenes, keyword captions, Strategy check, review fixes |
| `out_en/glass.srt` | Full narration subtitles timed from the actual audio; not burned in as visible subtitles |
| `out_en/glass_scene_starts.json` | Scene starts `[0.0, 3.692, 9.034, 15.177, 24.272]` s; audio duration `34.211292` s (starts unchanged) |
| `out_en/glass_narration.wav`, `out_en/glass_scene1.wav` … `glass_scene5.wav` | Local Kokoro narration; only scene 5 regenerated in the rebuild |
| `out_en/glass_overlay1.png` … `glass_overlay5.png`, `out_en/glass_overlay5b.png` | Full-frame purpose-drawn diagram frames; `overlay5b` is the closing card from 29.0 s |
| `out_en/glass_list.txt` | Image concat list: six timed segments (scenes 1-4, scene 5 first half, closing card) and a final hold frame |
| `out_en/glass_description.md`, `out_en/glass_disclosure.md` | Description and "Altered or synthetic content" declaration text |

## Sources — re-opened directly with `read` on 2026-11-28

Both source URLs already quoted in the research draft were opened directly with `read` again for this build. **First attempts failed; direct retries succeeded and no URL remained unusable.** No browser backend was used.

| Failed first attempt | Reason | Retry result |
| --- | --- | --- |
| https://courses.ems.psu.edu/matse81/book/export/html/2154 | `ECONNRESET` / `net::ERR_CONNECTION_RESET` | Direct `read` returned the full page body; quote confirmed verbatim |
| https://blog.cmog.org/2015/transparency-light-glass-art | HTTP 403 / bot protection on the first attempt | Direct `read` returned the full page body; both quotes confirmed verbatim |

| Organization | URL | Confirmed wording / use |
| --- | --- | --- |
| Penn State, College of Earth and Mineral Sciences, MATSE 81: "Why is Glass Transparent?" | https://courses.ems.psu.edu/matse81/book/export/html/2154 | "Glass's amorphous structure breaks up the band structure of SiO₂ such that there are no electronic states that electrons can jump to by absorbing visible light in glass." — scene 3 |
| The Corning Museum of Glass, "Transparency & Light in Glass & Art" (posted 2015-02-18 by Caitlin Hyde) | https://blog.cmog.org/2015/transparency-light-glass-art | "In glass, the space between these energy levels is broad enough that electrons require more energy than is provided by a photon of visible light to be moved from one level to the next. Since photons of visible light don't have enough energy to excite these electrons to move to higher energy levels, they are not absorbed and so they pass (or are transmitted) through the glass." / "Once light passes through the glass it may then be reflected from the surface of an object on the other side of the glass allowing us to see that object through the glass!" — scenes 4–5 |

Both are secondary explainers, not original papers. **We did not check the original paper.** The exact on-screen line `Original paper: not checked` remains in scene 5's heading card. The Penn State page also embeds a TED-Ed transcript credited to Mark Miodownik; it was read but no claim depends on it.

## Script and captions

Five scenes, 81 words. The heading and opening contain no question mark; the opening states the contradiction with no number, because neither checked page gives one (the documented exception in `SHORTS_STRATEGY.md`). Three sourced claims: Penn State (scene 3), The Corning Museum of Glass (scene 4, transmission and reflection). Scene 2 names both organizations. Scene 5 separates what we can say ("why light is not absorbed") from what our checked sources do not cover ("the reflected share"), then returns to the opening idea ("Clear glass, light still changes"). This is an evidence gap, not a claim that the physics is unknown; no number was added. Burned-in captions are keyword-only with two lines per scene; `out_en/glass.srt` carries the full narration and is not uploaded as a visible subtitle track.

On-screen lines: "Clear glass" / "Light still changes" (scene 1 and closing card), "Structure + electrons" / "Penn State / Corning", "No visible-light states" / "Penn State", "Photons pass through" / "Far side reflects — Corning", "We can say: not absorbed" / "Reflected share: not in sources". The scene-5 heading card is "What we cannot say" / "Original paper: not checked" / "Source: Penn State / Corning"; from 29.0 s the closing card returns to "Clear glass" / "Light still changes".

## Build details

Rebuild command (single run, exit 0, wall time 31.94 s):

```
PYTHONPATH=E:\yt-shorts-kit C:/Users/neoen/AppData/Local/Programs/Python/Python312/python.exe build_glass.py
```

- Voice: local Kokoro-82M `af_heart`, `en-us`, speed 0.88. Scene 5 was re-synthesized with the reviewed wording; scenes 1-4 were read from their unchanged WAVs. Gaps of 0.2 s between scenes and a 1.0 s tail are unchanged. No cloud TTS.
- Visuals: **purpose-drawn Pillow diagram frames made for this video**: incoming/outgoing light at a pane with a reflected part and a clear-of-arrow label; an amorphous network beside spaced energy levels; a visible photon too weak to lift an electron; light through glass reflecting from an object back to an eye; a can-say / evidence-not-covered split with a source-document icon (no misleading ratio bar); and the final "Clear glass / Light still changes" card. **No AI-generated image or video, no FreeVideo or MiniMax H3 clip, no real footage and no photo.** The diagrams are not synthetic media; the voice is.
- Music: 魔王魂 "Piano 12" (`assets/bgm_maou/maou_bgm_piano12.mp3`) at **0.06** volume, mixed with narration and `loudnorm=I=-14:TP=-1.5:LRA=11`. The music is not synthetic; no AI arrangement or training was used.
- Fonts: Noto Sans JP Bold / Medium / Regular, installed on Windows.
- Assembly: ffmpeg image concat from measured audio durations; `scale=1080:1920,fps=24`; H.264 yuv420p; AAC 192 kbit/s.
- Scene starts are unchanged: `0.0, 3.692, 9.034, 15.177, 24.272 s`; new narration duration `34.211292 s`. Scene lengths: 3.69, 5.34, 6.14, 9.10 and 9.94 s. Scene 5 now includes the closing card from 29.0 s (4.73 s of evidence-scope card plus 5.21 s of closing card). Scene 4 exceeds the 3–9 s target by 0.10 s and scene 5 by 0.94 s because the reviewed wording was kept intact; the total video remains inside the 30–45 s specification.

## Verification (run once after the rebuild)

```
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames,codec_name -show_entries format=duration -of default=noprint_wrappers=1 out_en/glass_fv.mp4
```

→ `codec_name=h264`, `width=1080`, `height=1920`, `r_frame_rate=24/1`, `nb_frames=823`, `duration=34.300000` (ffprobe exit 0).

```
ffmpeg -v error -i out_en/glass_fv.mp4 -f null -
```

→ full decode **exit 0**, no errors.

Result: 34.30 s is inside the 30–45 s specification; 1080x1920 at 24 fps; full decode clean. Overlays 1, 5 and 5b were inspected as PNGs: the moved yellow label is clear of the white arrows, the scene-5 card shows `Original paper: not checked` with the two-line "Reflected share: not in sources" caption, and the closing card returns to the opening idea. The SRT timings follow the measured scene starts.

## SHA-256 records (after the rebuild)

| File | SHA-256 |
| --- | --- |
| `out_en/glass_fv.mp4` | `73946dec60aadaffc484f269b751ae3fb71a4f2e0a365561d746749d7db1c761` |
| `out_en/glass_narration.wav` | `eb8d05b3b47d99469f52adfd15167c5c873731fdbdc48ceee05ccbb242ed3ba6` |
| `out_en/glass.srt` | `227ead9e38952e0d3eed0c75a64911be30c1a5a0bc919ec247c5709ece8fcc68` |
| `out_en/glass_scene_starts.json` | `9db04a1eee14354cef86edd3e686dfbc30577ebbdf7c9b6415fba596a51db391` |
| `build_glass.py` | `fc6b161b003307ed3ac6e52a9a5a90032a14a539ef148cffec74b9cc5601ae65` |
| `out_en/glass_script.md` | `3c114ffda5777bf183a41fdb3db30569786b37f4f82a6c6eb47755ca8f1ff8bd` |
| `out_en/glass_description.md` | `954868e4d60576b94df73157c47e22c79bf729981ddcb27ab9afea98bbc935a9` |
| `out_en/glass_disclosure.md` | `7500336bee90b60e80ecb99f992bea34e668545b6b09bbab25c277ac3be83a52` |

## Gate (2026-11-28)

- Fresh review of the revised build: `out_en/review_google_video_glass.md` (verdict 修正必要). Findings adjudicated: the reflection-share wording was already corrected to an evidence-gap statement with no unsourced number; "Light still changes" is supported by the checked Corning reflection sentence; "Original paper: not checked" stays per SPEC §4 and channel convention; keyword-only captions and the no-question-mark hook stay per SPEC/strategy; the small label/frame overlap is cosmetic and UI overlap needs a real-device check. No blocking change; upload permitted.
- Upload: done; private, scheduled 2026-12-14 21:30 JST, video ID `GKR0j0dyo18`.
- YouTube "Altered or synthetic content": `containsSyntheticMedia=True` is set by the Data API; detailed text is in `out_en/glass_disclosure.md`.
- Human listen-through and real-device safe-area check: not done.
- Commit: not done.

The agent applied the review fixes and performed source re-checking, writing, the single rebuild and machine verification; parent performed the fresh review and upload.
API verification: `videos.list` returned `privacyStatus=private`, `publishAt=2026-12-14T12:30:00Z`, `uploadStatus=uploaded`. The video ID is recorded in `out_en/upload_ids.json`.
