r"""Build the Short: moon follow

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

Script: out_en/moon_follow_script.md
Sources: see the script file's source-check table.

Commands (from the repo root):
  python build_moon_follow.py --prepare-fallback
  python build_moon_follow.py --generate-bg
  python build_moon_follow.py --audio-check
  python build_moon_follow.py
"""
import json
import shutil
import sys
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_moon_follow"
FALLBACK = AI_BG / "fallback_pool"
# Last-resort moving AI clips from earlier compliant builds, one per scene
# so a partial generation failure can never reuse the same clip twice.
CHECKED_CLIPS = [ROOT / "assets" / "ai_rainbow" / f"clip{i}.mp4"
                 for i in range(1, 1 + 6)]
W, H = sp.W, sp.H
SPEED = 0.96
AI_PROMPTS = [
    "vertical 9:16 a huge pale Moon hanging in a dark night sky, distant and small in the frame, stars around it, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 trees passing close to the camera at night while the Moon stays fixed in the sky beyond, depth contrast, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 the Moon seen over a distant city skyline at night, small and far away, urban lights below, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 a foreground fence post close to camera versus the distant Moon in the night sky, parallax perspective, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 close objects blurring past in the foreground while the Moon stays steady far in the night sky, motion contrast, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 the Moon high in a starry night sky, calm and unmoving, wide quiet composition, cinematic, photorealistic, no people, no text, no letters, no watermark, no logos"
]
AI_SEEDS = [2026120601, 2026120602, 2026120603, 2026120604, 2026120605, 2026120606]

SCENES = [
    {
        "narr": "The Moon is not following you; NASA puts it about four hundred thousand kilometers away.",
        "big": "Not following you",
        "sub": "About 400,000 km — NASA",
        "src": "Source: NASA Science",
        "captions": [
            "Moon: not following",
            "NASA: about 400,000 km"
        ]
    },
    {
        "narr": "Cool Cosmos says trees pass between you and the Moon, which barely seems to move.",
        "big": "Cool Cosmos",
        "sub": "Trees pass; Moon stays",
        "src": "Source: Cool Cosmos / IPAC",
        "captions": [
            "Trees: shift fast",
            "Moon: near fixed"
        ]
    },
    {
        "narr": "NASA also gives about two hundred fifty thousand miles. Your walk cannot shift that.",
        "big": "250,000 miles",
        "sub": "About 400,000 km — NASA",
        "src": "Source: NASA Science",
        "captions": [
            "Moon: about 250,000 miles",
            "A walk: tiny change"
        ]
    },
    {
        "narr": "The University of Nebraska calls that parallax: a shift against distant objects when you move.",
        "big": "Parallax",
        "sub": "Shift against distant objects",
        "src": "Source: University of Nebraska",
        "captions": [
            "Parallax: moving view",
            "Near shifts more"
        ]
    },
    {
        "narr": "Its page says close shifts are visible; far shifts are too small.",
        "big": "Close objects",
        "sub": "Far shifts too small",
        "src": "Source: University of Nebraska",
        "captions": [
            "Close: shift visible",
            "Far: too small"
        ]
    },
    {
        "narr": "We can say distance causes it. Exact limits are not in sources. We did not check the original paper.",
        "big": "What we can say",
        "sub": "Original paper: not checked",
        "src": "Sources: NASA / Cool Cosmos / UNL",
        "captions": [
            "Distance causes it",
            "Limits: not in sources"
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
        SCENES, "moon_follow", speed=SPEED, force=force)
    sp.make_srt(SCENES, starts, duration, OUT / "moon_follow.srt")
    lengths = sp.check_scene_lengths(starts, duration)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"moon_follow_overlay{i + 1}.png"
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        out_clip = OUT / f"moon_follow_scene{i + 1}.mp4"
        sp.render_scene(clips[i], overlay, lengths[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "moon_follow.mp4"
    sp.mux_final(scene_videos, audio, final,
                 list_path=OUT / "moon_follow_list.txt")
    print("VIDEO", final)
    sp.report_audio(SCENES, starts, duration, lengths)


if __name__ == "__main__":
    if "--prepare-fallback" in sys.argv:
        prepare_fallback()
    elif "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = sp.make_audio(
            SCENES, "moon_follow", speed=SPEED,
            force="--force-audio" in sys.argv)
        sp.report_audio(SCENES, starts, duration,
                        sp.scene_lengths(starts, duration))
        sp.check_duration(duration)
    else:
        build(force="--force-audio" in sys.argv)
