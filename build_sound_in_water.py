r"""Build the Short: sound in water

Rebuilt 2026-12-05 for SPEC §4 compliance: one perceptually different
AI-generated moving clip per scene (FreeVideo / MiniMax H3), serialized
through ``background_generator``; ``bgN.png`` files are gate samples only
and are never the background. The previous build reused frames from a
single AI clip or drew Pillow diagrams, both rejected by the tightened
rule; explanatory diagrams and any closing "final card" are dropped.
Overlays are the standard chrome panel, captions and source labels.
Music: 魔王魂 BGM at canonical mix.

Narration: local Kokoro-82M ``af_heart``, synthesized per scene (same
text as the reviewed script (SPEED 0.96)).

Script: out_en/sound_in_water_script.md
Sources: see the script file's source-check table.

Commands (from the repo root):
  python build_sound_in_water.py --prepare-fallback
  python build_sound_in_water.py --generate-bg
  python build_sound_in_water.py --audio-check
  python build_sound_in_water.py
"""
import json
import shutil
import sys
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_sound_in_water"
FALLBACK = AI_BG / "fallback_pool"
# Last-resort moving AI clips from earlier compliant builds, one per scene
# so a partial generation failure can never reuse the same clip twice.
CHECKED_CLIPS = [ROOT / "assets" / "ai_rainbow" / f"clip{i}.mp4"
                 for i in range(2, 2 + 6)]
W, H = sp.W, sp.H
SPEED = 0.96
AI_PROMPTS = [
    "vertical 9:16 an underwater scene in deep blue water, a diver's silhouette far below with bubbles rising, light rays from the surface, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 split view, calm air above a still lake surface and blue water below, the boundary line sharp across the frame, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 the ocean surface at dusk seen from just above the water, dark blue swells stretching to a dim horizon, last warm light fading on the waves, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 macro view of water molecules packed tightly together in a dense liquid, incompressible structure, scientific visualization mood, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 a small fish in clear water with visible vibration ripples spreading outward, sound traveling fast through liquid, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 quiet underwater scene, soft blue light rays filtering down through calm water, peaceful deep mood, cinematic, photorealistic, no people, no text, no letters, no watermark, no logos"
]
AI_SEEDS = [2026120601, 2026120602, 2026120603, 2026120604, 2026120605, 2026120606]

SCENES = [
    {
        "narr": "Sound is faster in water, not slower; a University of California page says about four times that of air.",
        "big": "Water: ~4x faster",
        "sub": "About 4x — UCLA Physics 5B",
        "src": "Source: University of California, Los Angeles",
        "captions": [
            "Water: ~4x faster",
            "Air: slower"
        ]
    },
    {
        "narr": "Its table lists one thousand four hundred eighty meters per second in water, three hundred forty three in air.",
        "big": "1480 vs 343",
        "sub": "Meters per second, at 20°C — UCLA",
        "src": "Source: UCLA Physics 5B",
        "captions": [
            "Water: 1480 m/s",
            "Air: 343 m/s"
        ]
    },
    {
        "narr": "NOAA says sound moves much faster in water, and its sound channel carries waves thousands of miles.",
        "big": "NOAA",
        "sub": "Faster in water; channel carries sound",
        "src": "Source: NOAA Ocean Service",
        "captions": [
            "NOAA: faster in water",
            "Channel: thousands of miles"
        ]
    },
    {
        "narr": "Boston University says liquids have higher bulk modulus, so they resist compression and carry sound faster.",
        "big": "Bulk modulus",
        "sub": "Liquids resist compression",
        "src": "Source: Boston University Physics",
        "captions": [
            "Liquids: higher bulk modulus",
            "Harder to compress"
        ]
    },
    {
        "narr": "So underwater, the air is not the fast lane.",
        "big": "Water is faster",
        "sub": "Water wins",
        "src": "Source: UCLA / NOAA / Boston U.",
        "captions": [
            "Water is faster",
            "Air: slower"
        ]
    },
    {
        "narr": "We can say water is faster. One fixed speed is not in sources. We did not check the original paper.",
        "big": "What we can say",
        "sub": "Original paper: not checked",
        "src": "Sources: UCLA / NOAA / Boston U.",
        "captions": [
            "Water is faster",
            "One fixed speed: not in sources"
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
        SCENES, "sound_in_water", speed=SPEED, force=force)
    sp.make_srt(SCENES, starts, duration, OUT / "sound_in_water.srt")
    lengths = sp.check_scene_lengths(starts, duration)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"sound_in_water_overlay{i + 1}.png"
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        out_clip = OUT / f"sound_in_water_scene{i + 1}.mp4"
        sp.render_scene(clips[i], overlay, lengths[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "sound_in_water.mp4"
    sp.mux_final(scene_videos, audio, final,
                 list_path=OUT / "sound_in_water_list.txt")
    print("VIDEO", final)
    sp.report_audio(SCENES, starts, duration, lengths)


if __name__ == "__main__":
    if "--prepare-fallback" in sys.argv:
        prepare_fallback()
    elif "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = sp.make_audio(
            SCENES, "sound_in_water", speed=SPEED,
            force="--force-audio" in sys.argv)
        sp.report_audio(SCENES, starts, duration,
                        sp.scene_lengths(starts, duration))
        sp.check_duration(duration)
    else:
        build(force="--force-audio" in sys.argv)
