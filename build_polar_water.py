r"""Build the Short: polar water

Rebuilt 2026-12-05 for SPEC §4 compliance: one perceptually different
AI-generated moving clip per scene (FreeVideo / MiniMax H3), serialized
through ``background_generator``; ``bgN.png`` files are gate samples only
and are never the background. The previous build reused frames from a
single AI clip or drew Pillow diagrams, both rejected by the tightened
rule; explanatory diagrams and any closing "final card" are dropped.
Overlays are the standard chrome panel, captions and source labels.
Music: 魔王魂 BGM at canonical mix.

Narration: local Kokoro-82M ``af_heart``, synthesized per scene (same
text as the reviewed script).

Script: out_en/polar_water_script.md
Sources: see the script file's source-check table.

Commands (from the repo root):
  python build_polar_water.py --prepare-fallback
  python build_polar_water.py --generate-bg
  python build_polar_water.py --audio-check
  python build_polar_water.py
"""
import json
import shutil
import sys
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_polar_water"
FALLBACK = AI_BG / "fallback_pool"
# Last-resort moving AI clips from earlier compliant builds, one per scene
# so a partial generation failure can never reuse the same clip twice.
CHECKED_CLIPS = [ROOT / "assets" / "ai_rainbow" / f"clip{i}.mp4"
                 for i in range(2, 2 + 6)]
W, H = sp.W, sp.H
SPEED = 0.88
AI_PROMPTS = [
    "vertical 9:16 dark arctic ocean water with a thin skin of ice forming at the edges, below freezing temperature, cold blue tones, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 split view of fresh water and seawater freezing, ice crystals forming differently in each, laboratory cold mood, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 arctic sea with frazil ice crystals suspended in near-freezing water, pale sun low on horizon, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 clear sea ice surface showing brine channels and trapped salt, crystalline structure macro, dark blue tones, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 cold seawater with tiny ice crystals suspended throughout, supercooled liquid barely below zero, cinematic macro, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 dark liquid ocean water beneath a shelf of ice, liquid persisting below freezing point, cold mysterious mood, cinematic, no people, no text, no letters, no watermark, no logos"
]
AI_SEEDS = [2026120601, 2026120602, 2026120603, 2026120604, 2026120605, 2026120606]

SCENES = [
    {
        "narr": "Sea water stays liquid below zero. NOAA says salt lowers freezing to about minus two Celsius.",
        "big": "Liquid below 0°C",
        "sub": "Salt lowers freezing — NOAA",
        "src": "Source: NOAA Jetstream",
        "captions": [
            "Sea water: liquid below 0°C",
            "Freezing: about -2°C (NOAA)"
        ]
    },
    {
        "narr": "Fresh water freezes at zero. NOAA gives minus two for thirty-five parts per thousand.",
        "big": "0°C vs about -2°C",
        "sub": "Fresh / sea water (35 ppt)",
        "src": "Source: NOAA Jetstream",
        "captions": [
            "Fresh water: 0°C",
            "35 ppt sea water: -2°C"
        ]
    },
    {
        "narr": "National Snow and Ice Data Center says polar sea water freezes at minus one point eight Celsius.",
        "big": "Polar: -1.8°C",
        "sub": "About 32 PSU — NSIDC",
        "src": "Source: National Snow and Ice Data Center",
        "captions": [
            "Polar sea water: -1.8°C",
            "NSIDC — about 32 PSU"
        ]
    },
    {
        "narr": "NOAA says sea ice contains very little salt; only the water freezes.",
        "big": "Ice keeps little salt",
        "sub": "Only the water freezes",
        "src": "Source: NOAA Ocean Service",
        "captions": [
            "Sea ice: very little salt",
            "Only water freezes"
        ]
    },
    {
        "narr": "We can say salt lowers freezing. One number for all polar water is not in sources.",
        "big": "What we can say",
        "sub": "What is not in sources",
        "src": "Original paper: not checked",
        "captions": [
            "Salt lowers freezing",
            "One number for all: not in sources"
        ]
    },
    {
        "narr": "Below zero, sea water can stay liquid. We did not check the original paper.",
        "big": "Sea water below 0°C",
        "sub": "Still liquid",
        "src": "Source: NOAA / NSIDC",
        "captions": [
            "Below 0°C: still liquid",
            "Original paper: not checked"
        ]
    }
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
        SCENES, "polar_water", speed=SPEED, force=force)
    sp.make_srt(SCENES, starts, duration, OUT / "polar_water.srt")
    lengths = sp.check_scene_lengths(starts, duration)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"polar_water_overlay{i + 1}.png"
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        out_clip = OUT / f"polar_water_scene{i + 1}.mp4"
        sp.render_scene(clips[i], overlay, lengths[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "polar_water.mp4"
    sp.mux_final(scene_videos, audio, final,
                 list_path=OUT / "polar_water_list.txt")
    print("VIDEO", final)
    sp.report_audio(SCENES, starts, duration, lengths)


if __name__ == "__main__":
    if "--prepare-fallback" in sys.argv:
        prepare_fallback()
    elif "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = sp.make_audio(
            SCENES, "polar_water", speed=SPEED,
            force="--force-audio" in sys.argv)
        sp.report_audio(SCENES, starts, duration,
                        sp.scene_lengths(starts, duration))
        sp.check_duration(duration)
    else:
        build(force="--force-audio" in sys.argv)
