r"""Build the Short: soap bubble colors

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

Script: out_en/soap_bubble_colors_script.md
Sources: see the script file's source-check table.

Commands (from the repo root):
  python build_soap_bubble_colors.py --prepare-fallback
  python build_soap_bubble_colors.py --generate-bg
  python build_soap_bubble_colors.py --audio-check
  python build_soap_bubble_colors.py
"""
import json
import shutil
import sys
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_soap_bubble_colors"
FALLBACK = AI_BG / "fallback_pool"
# Last-resort moving AI clips from earlier compliant builds, one per scene
# so a partial generation failure can never reuse the same clip twice.
CHECKED_CLIPS = [ROOT / "assets" / "ai_rainbow" / f"clip{i}.mp4"
                 for i in range(1, 1 + 6)]
W, H = sp.W, sp.H
SPEED = 0.88
AI_PROMPTS = [
    "vertical 9:16 extreme macro of a soap film surface, iridescent colors shifting and swirling in thin rainbow bands, dark background, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 macro view of a soap bubble wall, light waves interfering and overlapping inside the thin film, vivid shifting colors, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 a soap bubble with vertical colored bands, the colors slowly shifting as the film thins and drains under gravity, macro, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 patch of soap film showing thin-film interference, concentric swirls of rainbow color on black background, cinematic macro, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 a single soap bubble floating against a dark background, iridescent surface shimmering gently, minimal composition, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 a cluster of soap bubbles rising slowly, each surface flashing different interference colors, playful but calm mood, cinematic, no people, no text, no letters, no watermark, no logos"
]
AI_SEEDS = [2026120601, 2026120602, 2026120603, 2026120604, 2026120605, 2026120606]

SCENES = [
    {
        "narr": "Colorless soap film shows shifting color. Exploratorium says its skin is one millionth of an inch thick just before it pops.",
        "big": "Colorless film",
        "sub": "Shifting color — Exploratorium",
        "src": "Source: Exploratorium",
        "captions": [
            "No pigment",
            "One millionth of an inch"
        ]
    },
    {
        "narr": "Exploratorium says light reflected from the front and back of the film overlaps.",
        "big": "Two reflections",
        "sub": "Front and back — Exploratorium",
        "src": "Source: Exploratorium",
        "captions": [
            "Front + back",
            "Waves overlap"
        ]
    },
    {
        "narr": "The University of Colorado Boulder says colored bands form and shift as the film thins under gravity.",
        "big": "Colored bands",
        "sub": "Film thins under gravity",
        "src": "Source: University of Colorado Boulder",
        "captions": [
            "Colored bands",
            "Shift as film thins"
        ]
    },
    {
        "narr": "Michigan State University's physics text says different wavelengths strengthen at different thicknesses, so colors change.",
        "big": "Wavelengths",
        "sub": "Different wavelengths — MSU",
        "src": "Source: Michigan State University",
        "captions": [
            "Film thickness",
            "Determines color"
        ]
    },
    {
        "narr": "We can say reflections interfere, and color follows thickness. This bubble's exact thickness is not in our sources.",
        "big": "What we can say",
        "sub": "What is not in sources",
        "src": "Original paper: not checked",
        "captions": [
            "Reflections interfere",
            "Exact value: not in sources"
        ]
    },
    {
        "narr": "A colorless film, shifting color — made by its own thickness.",
        "big": "Thin-film color",
        "sub": "Made by film thickness",
        "src": "Source: Exploratorium / Colorado / Michigan State",
        "captions": [
            "Film thickness",
            "Determines color"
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
        SCENES, "soap_bubble_colors", speed=SPEED, force=force)
    sp.make_srt(SCENES, starts, duration, OUT / "soap_bubble_colors.srt")
    lengths = sp.check_scene_lengths(starts, duration)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"soap_bubble_colors_overlay{i + 1}.png"
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        out_clip = OUT / f"soap_bubble_colors_scene{i + 1}.mp4"
        sp.render_scene(clips[i], overlay, lengths[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "soap_bubble_colors.mp4"
    sp.mux_final(scene_videos, audio, final,
                 list_path=OUT / "soap_bubble_colors_list.txt")
    print("VIDEO", final)
    sp.report_audio(SCENES, starts, duration, lengths)


if __name__ == "__main__":
    if "--prepare-fallback" in sys.argv:
        prepare_fallback()
    elif "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = sp.make_audio(
            SCENES, "soap_bubble_colors", speed=SPEED,
            force="--force-audio" in sys.argv)
        sp.report_audio(SCENES, starts, duration,
                        sp.scene_lengths(starts, duration))
        sp.check_duration(duration)
    else:
        build(force="--force-audio" in sys.argv)
