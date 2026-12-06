r"""Build the Short: shadow sharpness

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

Script: out_en/shadow_sharpness_script.md
Sources: see the script file's source-check table.

Commands (from the repo root):
  python build_shadow_sharpness.py --prepare-fallback
  python build_shadow_sharpness.py --generate-bg
  python build_shadow_sharpness.py --audio-check
  python build_shadow_sharpness.py
"""
import json
import shutil
import sys
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_shadow_sharpness"
FALLBACK = AI_BG / "fallback_pool"
# Last-resort moving AI clips from earlier compliant builds, one per scene
# so a partial generation failure can never reuse the same clip twice.
CHECKED_CLIPS = [ROOT / "assets" / "ai_rainbow" / f"clip{i}.mp4"
                 for i in range(1, 1 + 6)]
W, H = sp.W, sp.H
SPEED = 0.88
AI_PROMPTS = [
    "vertical 9:16 the bright Sun low in a pale sky with crisp sharp shadows stretching across the ground, strong directional light, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 a small bright point light source casting a razor-sharp shadow of a simple object on a wall, dark room, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 a large diffuse glowing panel casting a soft blurry shadow with fuzzy edges, bright even light, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 a bare light bulb wrapped in aluminum foil with a tiny pinhole, a sharp beam and crisp shadow emerging through the hole, dark room, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 two shadows side by side on a wall, one razor sharp and one soft and blurry, same object, dramatic comparison, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 a tiny bright light source casting a crisp shadow with perfectly defined edges on a smooth surface, minimal composition, cinematic, no people, no text, no letters, no watermark, no logos"
]
AI_SEEDS = [2026120601, 2026120602, 2026120603, 2026120604, 2026120605, 2026120606]

SCENES = [
    {
        "narr": "Sharp or blurry — NASA: the Sun is 400 times bigger than the Moon, yet looks the same size.",
        "big": "Sharp or blurry",
        "sub": "400x — NASA",
        "src": "Source: NASA Science",
        "captions": [
            "Sharp or blurry",
            "400x — NASA"
        ]
    },
    {
        "narr": "University of Colorado Boulder: point sources cast sharp shadows.",
        "big": "Point source",
        "sub": "Sharp edge — CU Boulder",
        "src": "Source: Univ. of Colorado Boulder",
        "captions": [
            "Point source",
            "Sharp edge — CU Boulder"
        ]
    },
    {
        "narr": "The Exploratorium museum says a wide glowing source acts like many small ones; all blocked, umbra; partly blocked, penumbra.",
        "big": "Many small sources",
        "sub": "Umbra / penumbra",
        "src": "Source: Exploratorium",
        "captions": [
            "Many small sources",
            "Umbra / penumbra"
        ]
    },
    {
        "narr": "That lab wraps a bulb in foil with a pinhole; sharp shadows return.",
        "big": "Foil + pinhole",
        "sub": "Point source again",
        "src": "Source: CU Boulder",
        "captions": [
            "Foil + pinhole",
            "Point source again"
        ]
    },
    {
        "narr": "We can say: light size changes the edge. Not in checked sources: the paper's result. We did not check it.",
        "big": "We can say",
        "sub": "What is not in sources",
        "src": "Evidence limit",
        "captions": [
            "Light size -> edge",
            "Paper: not checked"
        ]
    },
    {
        "narr": "Smaller light, sharper shadow. We did not check the original paper.",
        "big": "Smaller light",
        "sub": "Sharper shadow",
        "src": "Original paper: not checked",
        "captions": [
            "Smaller light",
            "Sharper shadow"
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
        SCENES, "shadow_sharpness", speed=SPEED, force=force)
    sp.make_srt(SCENES, starts, duration, OUT / "shadow_sharpness.srt")
    lengths = sp.check_scene_lengths(starts, duration)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"shadow_sharpness_overlay{i + 1}.png"
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        out_clip = OUT / f"shadow_sharpness_scene{i + 1}.mp4"
        sp.render_scene(clips[i], overlay, lengths[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "shadow_sharpness.mp4"
    sp.mux_final(scene_videos, audio, final,
                 list_path=OUT / "shadow_sharpness_list.txt")
    print("VIDEO", final)
    sp.report_audio(SCENES, starts, duration, lengths)


if __name__ == "__main__":
    if "--prepare-fallback" in sys.argv:
        prepare_fallback()
    elif "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = sp.make_audio(
            SCENES, "shadow_sharpness", speed=SPEED,
            force="--force-audio" in sys.argv)
        sp.report_audio(SCENES, starts, duration,
                        sp.scene_lengths(starts, duration))
        sp.check_duration(duration)
    else:
        build(force="--force-audio" in sys.argv)
