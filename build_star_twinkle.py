r"""Build the Short: star twinkle

Rebuilt 2026-12-05 for SPEC §4 compliance: one perceptually different
AI-generated moving clip per scene (FreeVideo / MiniMax H3), serialized
through ``background_generator``; ``bgN.png`` files are gate samples only
and are never the background. The previous build reused frames from a
single AI clip or drew Pillow diagrams, both rejected by the tightened
rule; explanatory diagrams and any closing "final card" are dropped.
Overlays are the standard chrome panel, captions and source labels.
Music: 魔王魂 BGM at canonical mix.

Narration: local Kokoro-82M ``af_heart``, synthesized per scene (same
text as the reviewed script). SPEED is 0.92 (was 0.88) so the opening
scene stays within the 9 s limit; the old per-scene ``OPENING_SPEED``
re-synthesis exception is dropped.

Script: out_en/star_twinkle_script.md
Sources: see the script file's source-check table.

Commands (from the repo root):
  python build_star_twinkle.py --prepare-fallback
  python build_star_twinkle.py --generate-bg
  python build_star_twinkle.py --audio-check
  python build_star_twinkle.py
"""
import json
import shutil
import sys
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_star_twinkle"
FALLBACK = AI_BG / "fallback_pool"
# Last-resort moving AI clips from earlier compliant builds, one per scene
# so a partial generation failure can never reuse the same clip twice.
CHECKED_CLIPS = [ROOT / "assets" / "ai_rainbow" / f"clip{i}.mp4"
                 for i in range(2, 2 + 6)]
W, H = sp.W, sp.H
SPEED = 0.92
AI_PROMPTS = [
    "vertical 9:16 a single bright star shining steadily in a dark night sky, one clear point of light among faint stars, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 a starry night sky viewed through subtle air shimmer, starlight wobbling and bending in turbulent air, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 night sky above a warm city horizon, rising heat haze distorting the starlight, warm and cool air mixing, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 view from high above the atmosphere, Earth's curved limb glowing faintly blue at the bottom of the frame, one single steady brilliant star in the black sky above the horizon, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 twinkling stars reflected in a calm dark lake at night, the reflections shimmering gently, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 night sky with thin drifting cloud wisps crossing a field of stars, the stars shimmering and disappearing behind moving cloud edges, moody dark blue, cinematic, photorealistic, no people, no text, no letters, no watermark, no logos"
]
AI_SEEDS = [2026120601, 2026120602, 2026120603, 2026120604, 2026120605, 2026120606]

SCENES = [
    {
        "narr": "The star itself does not flicker; University of Virginia notes air's refractive index, one point zero zero zero three.",
        "big": "Not the star",
        "sub": "At sea level: 1.0003 — UVA",
        "src": "Source: University of Virginia",
        "captions": [
            "Not the star",
            "Air index: 1.0003"
        ]
    },
    {
        "narr": "NASA says pockets of slightly off-temperature air, in constant motion, distort the light paths from distant stars.",
        "big": "Moving air",
        "sub": "Light path bends — NASA",
        "src": "Source: NASA APOD",
        "captions": [
            "Moving air",
            "NASA: bent paths"
        ]
    },
    {
        "narr": "Florida State University's optics tutorial says hot and cold air bend light differently, shifting both path and brightness.",
        "big": "Hot / cold air",
        "sub": "Path + brightness shift",
        "src": "Source: Florida State / OSA",
        "captions": [
            "Hot / cold air",
            "Path + brightness"
        ]
    },
    {
        "narr": "Above the atmosphere, the tutorial says, that same star shines steadily.",
        "big": "Above the air",
        "sub": "Steady starlight — FSU",
        "src": "Source: Florida State / OSA",
        "captions": [
            "Above the air",
            "Starlight steady"
        ]
    },
    {
        "narr": "We can say air bends light. Star changes are not in our sources. We did not check the original paper.",
        "big": "What we can say",
        "sub": "What is not in sources",
        "src": "Original paper: not checked",
        "captions": [
            "Air bends light",
            "Star changes: not in sources"
        ]
    },
    {
        "narr": "Stars seem to flicker. The air moves, the star stays.",
        "big": "Air moves",
        "sub": "Stars seem to flicker",
        "src": "Source: NASA / FSU / UVA",
        "captions": [
            "Air moves",
            "Stars seem to flicker"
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
        SCENES, "star_twinkle", speed=SPEED, force=force)
    sp.make_srt(SCENES, starts, duration, OUT / "star_twinkle.srt")
    lengths = sp.check_scene_lengths(starts, duration)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"star_twinkle_overlay{i + 1}.png"
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        out_clip = OUT / f"star_twinkle_scene{i + 1}.mp4"
        sp.render_scene(clips[i], overlay, lengths[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "star_twinkle.mp4"
    sp.mux_final(scene_videos, audio, final,
                 list_path=OUT / "star_twinkle_list.txt")
    print("VIDEO", final)
    sp.report_audio(SCENES, starts, duration, lengths)


if __name__ == "__main__":
    if "--prepare-fallback" in sys.argv:
        prepare_fallback()
    elif "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = sp.make_audio(
            SCENES, "star_twinkle", speed=SPEED,
            force="--force-audio" in sys.argv)
        sp.report_audio(SCENES, starts, duration,
                        sp.scene_lengths(starts, duration))
        sp.check_duration(duration)
    else:
        build(force="--force-audio" in sys.argv)
