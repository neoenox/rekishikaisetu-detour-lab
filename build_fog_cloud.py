r"""Build the Short: fog cloud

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

Script: out_en/fog_cloud_script.md
Sources: see the script file's source-check table.

Commands (from the repo root):
  python build_fog_cloud.py --prepare-fallback
  python build_fog_cloud.py --generate-bg
  python build_fog_cloud.py --audio-check
  python build_fog_cloud.py
"""
import json
import shutil
import sys
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_fog_cloud"
FALLBACK = AI_BG / "fallback_pool"
# Last-resort moving AI clips from earlier compliant builds, one per scene
# so a partial generation failure can never reuse the same clip twice.
CHECKED_CLIPS = [ROOT / "assets" / "ai_rainbow" / f"clip{i}.mp4"
                 for i in range(2, 2 + 6)]
W, H = sp.W, sp.H
SPEED = 0.88
AI_PROMPTS = [
    "vertical 9:16 dense fog rolling over a rural road, visibility barely reaching the next field, white grey mist, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 a low fog bank sitting on green fields like a cloud touching the ground, soft diffused light, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 extreme macro of tiny water droplets suspended in air, fog particles drifting slowly, dark blurred background, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 fog hovering motionless just above the ground, no rain falling, still white mist over grass, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 a foggy forest path, soft white cloud at ground level between dark tree trunks, quiet mysterious mood, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 fog slowly lifting to reveal dark bare trees and a pale sky, the mist thinning, cinematic, no people, no text, no letters, no watermark, no logos"
]
AI_SEEDS = [2026120601, 2026120602, 2026120603, 2026120604, 2026120605, 2026120606]

SCENES = [
    {
        "narr": "Fog is a cloud you can walk through. NOAA's fog line: under one kilometre of visibility.",
        "big": "Ground-level cloud",
        "sub": "Under 1 km — NOAA/NWS",
        "src": "Source: NOAA/NWS JetStream",
        "captions": [
            "Ground-level cloud",
            "Under 1 km — NOAA/NWS"
        ]
    },
    {
        "narr": "NOAA's satellite service says fog is a kind of cloud that touches the ground.",
        "big": "Cloud touches ground",
        "sub": "NOAA NESDIS",
        "src": "Source: NOAA NESDIS",
        "captions": [
            "Cloud touches ground",
            "NOAA NESDIS"
        ]
    },
    {
        "narr": "NASA Earthdata describes fog as ground-level clouds of tiny water droplets.",
        "big": "Ground-level clouds",
        "sub": "Tiny droplets — NASA",
        "src": "Source: NASA Earthdata",
        "captions": [
            "Ground-level clouds",
            "Tiny droplets — NASA"
        ]
    },
    {
        "narr": "NOAA's National Weather Service says fog stays suspended; unlike drizzle, it does not fall.",
        "big": "Does not fall",
        "sub": "Unlike drizzle — NWS",
        "src": "Source: NOAA/NWS JetStream",
        "captions": [
            "Does not fall",
            "Unlike drizzle — NWS"
        ]
    },
    {
        "narr": "What we can say: a ground-level cloud under one kilometre, made of droplets.",
        "big": "We can say",
        "sub": "Ground-level cloud",
        "src": "Sources: NOAA / NASA",
        "captions": [
            "We can say",
            "Ground-level cloud"
        ]
    },
    {
        "narr": "What we cannot say: the original paper's definition. We did not check it. A cloud you can walk through.",
        "big": "We cannot say",
        "sub": "Original paper: not checked",
        "src": "Evidence limit",
        "captions": [
            "Not in sources",
            "Original paper"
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
        SCENES, "fog_cloud", speed=SPEED, force=force)
    sp.make_srt(SCENES, starts, duration, OUT / "fog_cloud.srt")
    lengths = sp.check_scene_lengths(starts, duration)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"fog_cloud_overlay{i + 1}.png"
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        out_clip = OUT / f"fog_cloud_scene{i + 1}.mp4"
        sp.render_scene(clips[i], overlay, lengths[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "fog_cloud.mp4"
    sp.mux_final(scene_videos, audio, final,
                 list_path=OUT / "fog_cloud_list.txt")
    print("VIDEO", final)
    sp.report_audio(SCENES, starts, duration, lengths)


if __name__ == "__main__":
    if "--prepare-fallback" in sys.argv:
        prepare_fallback()
    elif "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = sp.make_audio(
            SCENES, "fog_cloud", speed=SPEED,
            force="--force-audio" in sys.argv)
        sp.report_audio(SCENES, starts, duration,
                        sp.scene_lengths(starts, duration))
        sp.check_duration(duration)
    else:
        build(force="--force-audio" in sys.argv)
