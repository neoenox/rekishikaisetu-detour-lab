r"""Build the Short: cloud float

Rebuilt 2026-12-05 for SPEC §4 compliance: one perceptually different
AI-generated moving clip per scene (FreeVideo / MiniMax H3), serialized
through ``background_generator``; ``bgN.png`` files are gate samples only
and are never the background. The previous build reused frames from a
single AI clip or drew Pillow diagrams, both rejected by the tightened
rule; explanatory diagrams and any closing "final card" are dropped.
Overlays are the standard chrome panel, captions and source labels.
Music: 魔王魂 BGM at canonical mix.

Narration: local Kokoro-82M ``af_heart``, synthesized per scene (same
text as the reviewed script (SPEED 1.06)).

Script: out_en/cloud_float_script.md
Sources: see the script file's source-check table.

Commands (from the repo root):
  python build_cloud_float.py --prepare-fallback
  python build_cloud_float.py --generate-bg
  python build_cloud_float.py --audio-check
  python build_cloud_float.py
"""
import json
import shutil
import sys
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_cloud_float"
FALLBACK = AI_BG / "fallback_pool"
# Last-resort moving AI clips from earlier compliant builds, one per scene
# so a partial generation failure can never reuse the same clip twice.
CHECKED_CLIPS = [ROOT / "assets" / "ai_rainbow" / f"clip{i}.mp4"
                 for i in range(2, 2 + 6)]
W, H = sp.W, sp.H
SPEED = 1.06
AI_PROMPTS = [
    "vertical 9:16 a large white cumulus cloud floating in a deep blue sky, puffy and massive yet suspended, sunlight on its edges, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 the lower edge of a cloud releasing fine mist and small droplets, raindrops beginning to fall, soft grey light, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 warm air rising invisibly beneath a cloud, tiny droplets suspended and drifting upward inside the cloud body, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 a heavy dark rain cloud with rain shafts falling from its base, droplets too large to stay suspended, dramatic sky, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 a fluffy cumulus cloud drifting slowly, soft sunlight catching its rounded top, droplets glowing faintly, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 a towering white cumulus cloud in bright sunlight, massive and weighty yet floating, blue sky behind, cinematic, photorealistic, no people, no text, no letters, no watermark, no logos"
]
AI_SEEDS = [2026120601, 2026120602, 2026120603, 2026120604, 2026120605, 2026120606]

SCENES = [
    {
        "narr": "A small cumulus cloud weighs five hundred fifty tons, yet stays up. Its droplets are tiny.",
        "big": "550 tons, still up",
        "sub": "Tiny droplets — UCAR",
        "src": "Source: UCAR Center for Science Education",
        "captions": [
            "550 tons, still up",
            "Tiny droplets"
        ]
    },
    {
        "narr": "University Corporation for Atmospheric Research says droplets float; larger ones fall as rain.",
        "big": "Tiny drops float",
        "sub": "Larger ones fall — UCAR",
        "src": "Source: UCAR Center for Science Education",
        "captions": [
            "Tiny drops float",
            "Larger ones fall"
        ]
    },
    {
        "narr": "The National Oceanic and Atmospheric Administration says updrafts hold droplets until too heavy.",
        "big": "Updrafts hold drops",
        "sub": "Fall when too heavy — NOAA",
        "src": "Source: NOAA NESDIS",
        "captions": [
            "Updrafts hold drops",
            "Fall when too heavy"
        ]
    },
    {
        "narr": "NASA's Global Precipitation Measurement mission says drops and ice outgrow updraft support.",
        "big": "Grow past support",
        "sub": "Drops and ice — NASA GPM",
        "src": "Source: NASA GPM",
        "captions": [
            "Grow past support",
            "Drops and ice"
        ]
    },
    {
        "narr": "We can say tiny drops and rising air keep clouds up. No single fall threshold in sources. We did not check the original paper.",
        "big": "What we can say",
        "sub": "What is not in sources",
        "src": "Original paper: not checked",
        "captions": [
            "Tiny drops + rising air",
            "No fall threshold in sources"
        ]
    },
    {
        "narr": "A heavy cloud stays up on tiny droplets.",
        "big": "Heavy cloud stays up",
        "sub": "Its droplets are tiny",
        "src": "Source: UCAR / NOAA / NASA",
        "captions": [
            "Heavy cloud stays up",
            "Tiny droplets"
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
        SCENES, "cloud_float", speed=SPEED, force=force)
    sp.make_srt(SCENES, starts, duration, OUT / "cloud_float.srt")
    lengths = sp.check_scene_lengths(starts, duration)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"cloud_float_overlay{i + 1}.png"
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        out_clip = OUT / f"cloud_float_scene{i + 1}.mp4"
        sp.render_scene(clips[i], overlay, lengths[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "cloud_float.mp4"
    sp.mux_final(scene_videos, audio, final,
                 list_path=OUT / "cloud_float_list.txt")
    print("VIDEO", final)
    sp.report_audio(SCENES, starts, duration, lengths)


if __name__ == "__main__":
    if "--prepare-fallback" in sys.argv:
        prepare_fallback()
    elif "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = sp.make_audio(
            SCENES, "cloud_float", speed=SPEED,
            force="--force-audio" in sys.argv)
        sp.report_audio(SCENES, starts, duration,
                        sp.scene_lengths(starts, duration))
        sp.check_duration(duration)
    else:
        build(force="--force-audio" in sys.argv)
