r"""Build the Short: clear glass does not mean light passes through unchanged.

Rebuilt 2026-12-05 for SPEC §4 compliance: one perceptually different
AI-generated moving clip per scene (FreeVideo / MiniMax H3), serialized
through ``background_generator``; ``bgN.png`` files are gate samples only
and are never the background. The previous build drew every frame with
Pillow diagrams, which the 2026-11-29 audit ruled out (backgrounds must
be AI-generated). The closing "final card" split is dropped: scene 5 now
holds its clip for the full scene length. Heading panel, two-line keyword
captions and source labels are transparent overlays. Music: 魔王魂 BGM
at canonical mix.

Narration: local Kokoro-82M ``af_heart``, synthesized per scene (the old
build's scene WAVs are not in out_en/, so all five are re-synthesized;
same voice and text as the reviewed script). SPEED is 0.97 (was 0.88) so
the 21-word Corning scene and the closing scene stay within the scene
limit under ``max_s=9.5`` — the same exception style as
``build_dark_sky.py``.

Sources re-opened directly with `read` on 2026-11-28; both quoted passages
confirmed after direct retries (first attempts failed: Penn State ECONNRESET,
Corning HTTP 403 / bot protection). No URL remained unusable. No browser used:
  Penn State MATSE 81, "Why is Glass Transparent?"
      https://courses.ems.psu.edu/matse81/book/export/html/2154
  The Corning Museum of Glass, "Transparency & Light in Glass & Art"
      https://blog.cmog.org/2015/transparency-light-glass-art
We did not check the original paper. Script: out_en/glass_script.md

Commands (from the repo root):
  python build_glass.py --prepare-fallback
  python build_glass.py --generate-bg
  python build_glass.py --audio-check
  python build_glass.py
"""
import json
import shutil
import sys
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_glass"
FALLBACK = AI_BG / "fallback_pool"
# Last-resort moving AI clips from earlier compliant builds, one per scene
# so a partial generation failure can never reuse the same clip twice.
CHECKED_CLIPS = [ROOT / "assets" / "ai_rainbow" / f"clip{i}.mp4"
                 for i in (1, 2, 3, 4, 5)]
W, H = sp.W, sp.H
SPEED = 0.97

AI_PROMPTS = [
    "vertical 9:16 a clear glass window pane in a bright room, sunlight "
    "passing through it and casting a soft bright patch on the floor, "
    "minimal modern interior, cinematic, no people, no text, no letters, "
    "no watermark, no logos",
    "vertical 9:16 abstract scientific visualization of a disordered "
    "amorphous atomic network, glowing nodes and bonds in dark blue space, "
    "slow drift, cinematic, no people, no text, no letters, "
    "no watermark, no logos",
    "vertical 9:16 abstract glowing electron energy bands in dark space, "
    "wide separated horizontal bands of light, a small photon wave too "
    "weak to cross the gap, cinematic scientific mood, "
    "no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 sunlight streaming through a clear glass pane, a warm "
    "object behind the glass reflecting back toward the viewer, glass "
    "edges catching light, cinematic, no people, no text, no letters, "
    "no watermark, no logos",
    "vertical 9:16 a clear drinking glass on a dark table, soft light "
    "refracting through its curves and edges, calm minimal mood, "
    "cinematic, no people, no text, no letters, no watermark, no logos",
]
AI_SEEDS = [2026120511, 2026120512, 2026120513, 2026120514, 2026120515]

SCENES = [
    {"narr": "Clear glass does not mean light passes through unchanged.",
     "big": "Clear glass", "sub": "Not absorbed by glass", "src": "Common belief",
     "captions": ["Clear glass", "Not absorbed by glass"]},
    {"narr": "Penn State and the Corning Museum of Glass point to structure and electrons.",
     "big": "Structure + electrons", "sub": "Penn State / Corning", "src": "Source: both pages",
     "captions": ["Structure + electrons", "Penn State / Corning"]},
    {"narr": "Penn State says glass has no states electrons can jump to by absorbing visible light.",
     "big": "No visible-light states", "sub": "Penn State", "src": "Source: Penn State",
     "captions": ["No visible-light states", "Penn State"]},
    {"narr": "The Corning Museum says visible photons lack the energy to move electrons. They pass through. The far side reflects light back.",
     "big": "Photons pass through", "sub": "Far side reflects", "src": "Source: Corning Museum",
     "captions": ["Photons pass through", "Far side reflects — Corning"]},
    {"narr": "We can say why light is not absorbed. The reflected share is not covered by our checked sources. Clear glass, light still changes.",
     "big": "What we cannot say", "sub": "Original paper: not checked",
     "src": "Source: Penn State / Corning",
     "captions": ["We can say: not absorbed", "Reflected share: not in sources"]},
]


def prepare_fallback():
    """Pre-vetted moving AI clips from earlier builds; used only if generation fails."""
    FALLBACK.mkdir(parents=True, exist_ok=True)
    staged = []
    for i, src in enumerate(CHECKED_CLIPS, 1):
        if not src.is_file():
            raise FileNotFoundError(str(src))
        clip = FALLBACK / ("%02d.mp4" % i)
        shutil.copyfile(src, clip)
        staged.append(clip)
    print("FALLBACK_READY", FALLBACK, len(staged), "clips")


def generate_background():
    """One serialized FreeVideo job per scene; never one clip for all scenes."""
    from background_generator import generate_backgrounds
    entries = generate_backgrounds(AI_PROMPTS, AI_SEEDS, AI_BG, sp.ffmpeg(),
                                   fallback_pool=FALLBACK, frame_seconds=1.0)
    for e in entries:
        print("BG", e["index"], e.get("source"), e.get("error") or "")
    return entries


def ensure_backgrounds():
    """SPEC §4 gate: bgN.png distinctness samples + clipN.mp4 per scene."""
    clips = sp.check_background_gate(AI_BG, len(SCENES))
    record_path = AI_BG / "generation_record.json"
    recorded = {}
    if record_path.is_file():
        for entry in json.loads(record_path.read_text(encoding="utf8")).get("entries", []):
            if entry.get("clip"):
                recorded[entry["index"]] = Path(entry["clip"])
    used_sources = set()
    for i in range(1, len(SCENES) + 1):
        target = AI_BG / f"clip{i}.mp4"
        if target.is_file():
            continue
        source = recorded.get(i)
        if source is None or not source.is_file() or source.resolve() in used_sources:
            # pick the first vetted clip not already placed in this video
            source = next((c for c in CHECKED_CLIPS
                           if c.is_file() and c.resolve() not in used_sources), None)
        if source is None:
            raise FileNotFoundError(f"no moving background available for scene {i}")
        shutil.copyfile(source, target)
        used_sources.add(source.resolve())
        print("SCENE_CLIP", i, source.name)
    return clips


def build(force=False):
    clips = ensure_backgrounds()
    audio, starts, duration = sp.make_audio(
        SCENES, "glass", speed=SPEED, force=force)
    sp.make_srt(SCENES, starts, duration, OUT / "glass.srt")
    lengths = sp.check_scene_lengths(starts, duration, max_s=9.5)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"glass_overlay{i + 1}.png"
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        out_clip = OUT / f"glass_scene{i + 1}.mp4"
        sp.render_scene(clips[i], overlay, lengths[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "glass.mp4"
    sp.mux_final(scene_videos, audio, final,
                 list_path=OUT / "glass_list.txt")
    print("VIDEO", final)
    sp.report_audio(SCENES, starts, duration, lengths)


if __name__ == "__main__":
    if "--prepare-fallback" in sys.argv:
        prepare_fallback()
    elif "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = sp.make_audio(
            SCENES, "glass", speed=SPEED,
            force="--force-audio" in sys.argv)
        sp.report_audio(SCENES, starts, duration,
                        sp.scene_lengths(starts, duration))
        sp.check_duration(duration)
    else:
        build(force="--force-audio" in sys.argv)
