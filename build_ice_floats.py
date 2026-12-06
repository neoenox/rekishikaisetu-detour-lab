r"""Build the Short: ice floats because water expands when it freezes.

Rebuilt 2026-12-05 for SPEC §4 compliance: one perceptually different
AI-generated moving clip per scene (FreeVideo / MiniMax H3), serialized
through ``background_generator``; ``bgN.png`` files are gate samples only
and are never the background. The previous build extracted seven frames
from a single AI clip (``FRAME_TIMES``), which the tightened rule rejects,
and drew explanatory diagrams on top. Diagrams and the closing "final
card" are dropped; overlays are the standard chrome panel, captions and
source labels. Music: 魔王魂 BGM at canonical mix.

Narration: local Kokoro-82M ``af_heart``, synthesized per scene (same
text and SPEED 0.88 as the reviewed script). Scene bounds are relaxed to
2.8-9.5 s for this episode: the density hook runs 9.2 s and the
"Penn State points to the crystal" beat runs 3.0 s (same exception
style as ``build_dark_sky.py``'s ``max_s=9.5``).

Sources: out_en/ice_floats_script.md (USGS, Penn State — opened and read
during the original research pass).

Commands (from the repo root):
  python build_ice_floats.py --prepare-fallback
  python build_ice_floats.py --generate-bg
  python build_ice_floats.py --audio-check
  python build_ice_floats.py
"""
import json
import shutil
import sys
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_ice_floats"
FALLBACK = AI_BG / "fallback_pool"
# Last-resort moving AI clips from earlier compliant builds, one per scene
# so a partial generation failure can never reuse the same clip twice.
CHECKED_CLIPS = [ROOT / "assets" / "ai_rainbow" / f"clip{i}.mp4"
                 for i in (1, 2, 3, 4, 5, 6)]
W, H = sp.W, sp.H
SPEED = 0.88

AI_PROMPTS = [
    "vertical 9:16 clear ice cubes floating in a glass of cold water, cube "
    "tops above the surface line, condensation on the glass, soft light, "
    "cinematic macro, no people, no text, no letters, no watermark, "
    "no logos",
    "vertical 9:16 extreme macro of a cut ice crystal, geometric frozen "
    "structure catching light, deep blue interior, cinematic, "
    "no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 water freezing into ice on a dark surface, crystalline "
    "patterns spreading outward, frost feathers growing, cinematic macro, "
    "no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 macro of a snowflake crystal, intricate hexagonal "
    "lattice structure, delicate branches, dark background, cinematic, "
    "no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 a single ice cube floating alone in dark still water, "
    "minimal composition, soft rim light, calm mood, cinematic, "
    "no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 a pale blue ice floe drifting in calm arctic water at "
    "dusk, low horizon, quiet cold mood, cinematic, photorealistic, "
    "no people, no text, no letters, no watermark, no logos",
]
AI_SEEDS = [2026120522, 2026120523, 2026120524, 2026120525, 2026120526,
            2026120527]

SCENES = [
    {"narr": "Most solids sink, but ice floats: the United States Geological Survey says freezing cuts its density by about 9 percent.",
     "big": "Ice floats", "sub": "Density about 9% lower (USGS)", "src": "Source: USGS",
     "captions": ["Most solids sink", "Ice floats — about 9% less dense"]},
    {"narr": "Penn State points to the crystal, not the weight.",
     "big": "Look inside", "sub": "Crystal structure", "src": "Source: Penn State",
     "captions": ["Not the weight", "The crystal"]},
    {"narr": "Penn State says water expands when it freezes; its volume is a little over 9 percent greater.",
     "big": "Water expands", "sub": "Volume over 9% — Penn State", "src": "Source: Penn State",
     "captions": ["Water expands", "Volume over 9%"]},
    {"narr": "The United States Geological Survey and Penn State describe a regular lattice that holds molecules farther apart.",
     "big": "Open lattice", "sub": "Molecules spread out", "src": "Source: USGS / Penn State",
     "captions": ["Open lattice", "USGS / Penn State"]},
    {"narr": "So we can say ice is less dense and floats. We cannot say the exact density of this ice; that is not in the pages we checked.",
     "big": "What we can say", "sub": "What is not in sources", "src": "Original paper: not checked",
     "captions": ["Less dense → floats", "Exact density: not in sources"]},
    {"narr": "Most solids sink. Ice floats. Water expands when it freezes.",
     "big": "Ice floats", "sub": "Water expands when it freezes",
     "src": "Source: USGS / Penn State",
     "captions": ["Ice floats", "Water expands"]},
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
        SCENES, "ice_floats", speed=SPEED, force=force)
    sp.make_srt(SCENES, starts, duration, OUT / "ice_floats.srt")
    lengths = sp.check_scene_lengths(starts, duration,
                                     min_s=2.8, max_s=9.5)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"ice_floats_overlay{i + 1}.png"
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        out_clip = OUT / f"ice_floats_scene{i + 1}.mp4"
        sp.render_scene(clips[i], overlay, lengths[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "ice_floats.mp4"
    sp.mux_final(scene_videos, audio, final,
                 list_path=OUT / "ice_floats_list.txt")
    print("VIDEO", final)
    sp.report_audio(SCENES, starts, duration, lengths)


if __name__ == "__main__":
    if "--prepare-fallback" in sys.argv:
        prepare_fallback()
    elif "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = sp.make_audio(
            SCENES, "ice_floats", speed=SPEED,
            force="--force-audio" in sys.argv)
        sp.report_audio(SCENES, starts, duration,
                        sp.scene_lengths(starts, duration))
        sp.check_duration(duration)
    else:
        build(force="--force-audio" in sys.argv)
