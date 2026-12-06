r"""Build the Short: mirror flip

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

Script: out_en/mirror_flip_script.md
Sources: see the script file's source-check table.

Commands (from the repo root):
  python build_mirror_flip.py --prepare-fallback
  python build_mirror_flip.py --generate-bg
  python build_mirror_flip.py --audio-check
  python build_mirror_flip.py
"""
import json
import shutil
import sys
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_mirror_flip"
FALLBACK = AI_BG / "fallback_pool"
# Last-resort moving AI clips from earlier compliant builds, one per scene
# so a partial generation failure can never reuse the same clip twice.
CHECKED_CLIPS = [ROOT / "assets" / "ai_rainbow" / f"clip{i}.mp4"
                 for i in range(1, 1 + 6)]
W, H = sp.W, sp.H
SPEED = 0.88
AI_PROMPTS = [
    "vertical 9:16 a hand mirror on a stand reflecting a bright room, the reflection showing the scene back-to-front, soft daylight, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 a finger pointing toward a mirror, the reflected finger in the glass pointing back, minimal composition, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 a tall mirror leaning against a white wall, its reflection perfectly symmetrical, soft shadows, calm mood, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 an open book held up close to a mirror, the pages and text appearing reversed in the reflection, shallow depth of field, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 a round mirror reflecting an analog clock, the clock hands appearing swapped in the glass, dark wall background, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 extreme close-up of a mirror edge, the reflection meeting the real object at the boundary line, abstract minimal composition, cinematic, no people, no text, no letters, no watermark, no logos"
]
AI_SEEDS = [2026120601, 2026120602, 2026120603, 2026120604, 2026120605, 2026120606]

SCENES = [
    {
        "narr": "A mirror reverses one direction: front and back, not left and right. Exploratorium and UC Riverside agree.",
        "big": "Mirror reversal",
        "sub": "One direction: front/back",
        "src": "Source: Exploratorium / UC Riverside",
        "captions": [
            "Not left ↔ right",
            "Front ↔ back — one direction"
        ]
    },
    {
        "narr": "Point at the mirror. Your reflection points back. That is the change.",
        "big": "Try it",
        "sub": "Point toward the mirror",
        "src": "Demo: Purdue University",
        "captions": [
            "Point at mirror",
            "Image points back"
        ]
    },
    {
        "narr": "Purdue University says the front to back reversal is real; the left right swap is our interpretation.",
        "big": "Our interpretation",
        "sub": "Bilateral symmetry — Purdue",
        "src": "Source: Purdue University",
        "captions": [
            "Front/back is real",
            "Left/right: our reading"
        ]
    },
    {
        "narr": "The Exploratorium says text looks reversed because you see its backside, back to front, not side to side.",
        "big": "Reading text",
        "sub": "Back to front — Exploratorium",
        "src": "Source: Exploratorium",
        "captions": [
            "Text reversed",
            "Backside — not sideways"
        ]
    },
    {
        "narr": "We can say: front and back reverse. We cannot say the exact neural mechanism; only psychology and geometry are covered in the pages we checked.",
        "big": "What we can say",
        "sub": "What is not in sources",
        "src": "Original paper: not checked",
        "captions": [
            "Front/back reverse",
            "Neural mechanism: not in sources"
        ]
    },
    {
        "narr": "A mirror does not swap left and right. It reverses front and back.",
        "big": "Front ↔ back",
        "sub": "Not left ↔ right",
        "src": "Source: Exploratorium / Purdue",
        "captions": [
            "No left-right swap",
            "Front ↔ back"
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
        SCENES, "mirror_flip", speed=SPEED, force=force)
    sp.make_srt(SCENES, starts, duration, OUT / "mirror_flip.srt")
    lengths = sp.check_scene_lengths(starts, duration)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"mirror_flip_overlay{i + 1}.png"
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        out_clip = OUT / f"mirror_flip_scene{i + 1}.mp4"
        sp.render_scene(clips[i], overlay, lengths[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "mirror_flip.mp4"
    sp.mux_final(scene_videos, audio, final,
                 list_path=OUT / "mirror_flip_list.txt")
    print("VIDEO", final)
    sp.report_audio(SCENES, starts, duration, lengths)


if __name__ == "__main__":
    if "--prepare-fallback" in sys.argv:
        prepare_fallback()
    elif "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = sp.make_audio(
            SCENES, "mirror_flip", speed=SPEED,
            force="--force-audio" in sys.argv)
        sp.report_audio(SCENES, starts, duration,
                        sp.scene_lengths(starts, duration))
        sp.check_duration(duration)
    else:
        build(force="--force-audio" in sys.argv)
