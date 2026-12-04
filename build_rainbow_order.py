r"""Build the Short: rainbow order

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

Script: out_en/rainbow_order_script.md
Sources: see the script file's source-check table.

Commands (from the repo root):
  python build_rainbow_order.py --prepare-fallback
  python build_rainbow_order.py --generate-bg
  python build_rainbow_order.py --audio-check
  python build_rainbow_order.py
"""
import json
import shutil
import sys
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_rainbow_order"
FALLBACK = AI_BG / "fallback_pool"
# Last-resort moving AI clips from earlier compliant builds, one per scene
# so a partial generation failure can never reuse the same clip twice.
CHECKED_CLIPS = [ROOT / "assets" / "ai_rainbow" / f"clip{i}.mp4"
                 for i in range(2, 2 + 6)]
W, H = sp.W, sp.H
SPEED = 0.95
AI_PROMPTS = [
    "vertical 9:16 a double rainbow over a green valley after rain, primary and secondary bows with reversed color order, dramatic sky, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 close view of a rainbow arc, smooth color bands running red on the outer edge to violet on the inner edge, soft clouds, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 macro of water droplets on a window splitting sunlight into tiny rainbows, refraction and dispersion, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 a full rainbow arc over dark mountains, continuous smooth bands of color without hard edges, moody sky, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 two faint rainbow arcs side by side in a cloudy sky, the same color order repeating, subtle light, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 a fading rainbow dissolving into grey clouds, soft indistinct colors, quiet unresolved mood, cinematic, no people, no text, no letters, no watermark, no logos"
]
AI_SEEDS = [2026120601, 2026120602, 2026120603, 2026120604, 2026120605, 2026120606]

SCENES = [
    {
        "narr": "Classic rainbow colors run red to violet, except the second bow, which flips them.",
        "big": "Classic color order",
        "sub": "But the second bow flips",
        "src": "Source: NOAA NESDIS",
        "captions": [
            "Red to violet",
            "Second bow flips"
        ]
    },
    {
        "narr": "University of Arizona says wavelength sets the order: longest first.",
        "big": "Always ordered",
        "sub": "Longest wavelength first",
        "src": "Source: University of Arizona",
        "captions": [
            "Longest first",
            "Same order — UArizona"
        ]
    },
    {
        "narr": "A second reflection flips the order. NOAA says violet bends most inside a drop, red least.",
        "big": "Second bounce",
        "sub": "Violet bends most",
        "src": "Source: NOAA NESDIS",
        "captions": [
            "Second bounce flips",
            "Violet bends most — NOAA"
        ]
    },
    {
        "narr": "Met Office lists red, orange, yellow, green, blue, indigo, violet — and says the colors are continuous.",
        "big": "Seven: ROYGBIV",
        "sub": "Really: continuous hues",
        "src": "Source: Met Office",
        "captions": [
            "Seven: ROYGBIV",
            "Actually continuous"
        ]
    },
    {
        "narr": "What we can say: the order follows wavelength, so it repeats.",
        "big": "We can say",
        "sub": "Wavelength order repeats",
        "src": "Sources: NOAA / UArizona / Met Office",
        "captions": [
            "We can say",
            "Wavelength order"
        ]
    },
    {
        "narr": "What we cannot say: an exact band count. Our sources list six and seven. Red on top, violet below, again and again.",
        "big": "We cannot say",
        "sub": "Exact band count: six or seven",
        "src": "Evidence limit",
        "captions": [
            "Not in sources",
            "Exact band count"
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
        SCENES, "rainbow_order", speed=SPEED, force=force)
    sp.make_srt(SCENES, starts, duration, OUT / "rainbow_order.srt")
    lengths = sp.check_scene_lengths(starts, duration)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"rainbow_order_overlay{i + 1}.png"
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        out_clip = OUT / f"rainbow_order_scene{i + 1}.mp4"
        sp.render_scene(clips[i], overlay, lengths[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "rainbow_order.mp4"
    sp.mux_final(scene_videos, audio, final,
                 list_path=OUT / "rainbow_order_list.txt")
    print("VIDEO", final)
    sp.report_audio(SCENES, starts, duration, lengths)


if __name__ == "__main__":
    if "--prepare-fallback" in sys.argv:
        prepare_fallback()
    elif "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = sp.make_audio(
            SCENES, "rainbow_order", speed=SPEED,
            force="--force-audio" in sys.argv)
        sp.report_audio(SCENES, starts, duration,
                        sp.scene_lengths(starts, duration))
        sp.check_duration(duration)
    else:
        build(force="--force-audio" in sys.argv)
