r"""Build the Short: dark sky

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

Script: out_en/dark_sky_script.md
Sources: see the script file's source-check table.

Commands (from the repo root):
  python build_dark_sky.py --prepare-fallback
  python build_dark_sky.py --generate-bg
  python build_dark_sky.py --audio-check
  python build_dark_sky.py
"""
import json
import shutil
import sys
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_dark_sky"
FALLBACK = AI_BG / "fallback_pool"
# Last-resort moving AI clips from earlier compliant builds, one per scene
# so a partial generation failure can never reuse the same clip twice.
CHECKED_CLIPS = [ROOT / "assets" / "ai_rainbow" / f"clip{i}.mp4"
                 for i in range(1, 1 + 6)]
W, H = sp.W, sp.H
SPEED = 0.88
AI_PROMPTS = [
    "vertical 9:16 a vast starry night sky over a dark mountain silhouette, countless tiny stars, deep indigo black sky, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 a bright spiral galaxy seen from the side, glowing core and sweeping arms, deep black space, no foreground stars, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 a blazing bright daytime sky with the pale sun high overhead, washed out blue, the stars invisible in the glare, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 deep space view of distant galaxies and faint stars, dark cosmos with subtle nebula glow, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 night sky above a small mountain village, warm lit windows of houses glowing across the lower third of the frame, countless stars overhead, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 Earth seen from deep space at night, the lower half of the frame filled with Earth's dark surface densely dotted with warm city lights, thin blue atmospheric limb along the top edge, starfield above, cinematic, photorealistic, no people, no text, no letters, no watermark, no logos"
]
AI_SEEDS = [2026120601, 2026120702, 2026120603, 2026120604, 2026120605, 2026120606]

SCENES = [
    {
        "narr": "13.8 billion years, and the night sky is still dark. NASA gives that age. Time is the clue.",
        "big": "13.8 billion years",
        "sub": "NASA — still dark",
        "src": "Source: NASA Science",
        "captions": [
            "13.8 billion years",
            "NASA — still dark"
        ]
    },
    {
        "narr": "The European Space Agency: every direction in an eternal universe should end on a star.",
        "big": "Every direction",
        "sub": "a star — ESA",
        "src": "Source: European Space Agency",
        "captions": [
            "Every direction",
            "a star — ESA"
        ]
    },
    {
        "narr": "Penn State: more distant stars are fainter, but far more numerous. The sky should look like daytime.",
        "big": "Fainter, more stars",
        "sub": "daytime sky — Penn State",
        "src": "Source: Penn State ASTRO 801",
        "captions": [
            "Fainter, more stars",
            "daytime sky — Penn State"
        ]
    },
    {
        "narr": "The European Space Agency says light from the farthest corners has not reached us.",
        "big": "Light still traveling",
        "sub": "not here yet — ESA",
        "src": "Source: European Space Agency",
        "captions": [
            "Light still traveling",
            "not here yet — ESA"
        ]
    },
    {
        "narr": "We can say: light takes time. Not in checked sources: the original paper's result.",
        "big": "We can say",
        "sub": "What is not in sources",
        "src": "Evidence limit",
        "captions": [
            "Light takes time",
            "Not in sources"
        ]
    },
    {
        "narr": "13.8 billion years, and still dark. We did not check the original paper.",
        "big": "13.8 billion years",
        "sub": "still dark",
        "src": "Original paper: not checked",
        "captions": [
            "13.8 billion years",
            "still dark"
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
        SCENES, "dark_sky", speed=SPEED, force=force)
    sp.make_srt(SCENES, starts, duration, OUT / "dark_sky.srt")
    lengths = sp.check_scene_lengths(starts, duration, max_s=9.5)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"dark_sky_overlay{i + 1}.png"
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        out_clip = OUT / f"dark_sky_scene{i + 1}.mp4"
        sp.render_scene(clips[i], overlay, lengths[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "dark_sky.mp4"
    sp.mux_final(scene_videos, audio, final,
                 list_path=OUT / "dark_sky_list.txt")
    print("VIDEO", final)
    sp.report_audio(SCENES, starts, duration, lengths)


if __name__ == "__main__":
    if "--prepare-fallback" in sys.argv:
        prepare_fallback()
    elif "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = sp.make_audio(
            SCENES, "dark_sky", speed=SPEED,
            force="--force-audio" in sys.argv)
        sp.report_audio(SCENES, starts, duration,
                        sp.scene_lengths(starts, duration))
        sp.check_duration(duration)
    else:
        build(force="--force-audio" in sys.argv)
