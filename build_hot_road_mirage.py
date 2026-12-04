r"""Build the Short: a dry road can look covered in water.

Rebuilt 2026-12-05 for SPEC §4 compliance: one perceptually different
AI-generated moving clip per scene (FreeVideo / MiniMax H3), serialized
through ``background_generator``; ``bgN.png`` files are gate samples only
and are never the background. The previous build extracted seven frames
from a single AI clip (``FRAME_TIMES``), which the tightened rule rejects,
and drew explanatory diagrams on top. Diagrams and the closing "final
card" are dropped; overlays are the standard chrome panel, captions and
source labels. Music: 魔王魂 BGM at canonical mix.

Narration: local Kokoro-82M ``af_heart``, synthesized per scene (same
text and SPEED 0.88 as the reviewed script).

Sources: out_en/hot_road_mirage_script.md (Hong Kong Observatory, FSU
Optics, Harvard demo — opened and read during the original research pass).

Commands (from the repo root):
  python build_hot_road_mirage.py --prepare-fallback
  python build_hot_road_mirage.py --generate-bg
  python build_hot_road_mirage.py --audio-check
  python build_hot_road_mirage.py
"""
import json
import shutil
import sys
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_hot_road_mirage"
FALLBACK = AI_BG / "fallback_pool"
# Last-resort moving AI clips from earlier compliant builds, one per scene
# so a partial generation failure can never reuse the same clip twice.
CHECKED_CLIPS = [ROOT / "assets" / "ai_rainbow" / f"clip{i}.mp4"
                 for i in (2, 3, 4, 5, 6, 7)]
W, H = sp.W, sp.H
SPEED = 0.88

AI_PROMPTS = [
    "vertical 9:16 a long empty desert highway under a blazing sun, heat "
    "shimmer rising off the asphalt making the road look wet, "
    "heat-haze mirage, cinematic, no people, no text, no letters, "
    "no watermark, no logos",
    "vertical 9:16 close view of a hot road surface with heat waves "
    "distorting the view, the blue sky appearing reflected in the "
    "shimmering pavement like water, cinematic, no people, no text, "
    "no letters, no watermark, no logos",
    "vertical 9:16 rising columns of hot air above sun-baked asphalt, "
    "visible heat distortion waves bending the view of the sky, "
    "cinematic macro, no people, no text, no letters, no watermark, "
    "no logos",
    "vertical 9:16 a desert highway mirage, the road ahead looking like a "
    "sheet of reflective water under the sky, shimmering illusion, "
    "cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 blue sky and clouds reflected in what appears to be a "
    "wet road surface but is only hot air shimmer, low camera near the "
    "asphalt, cinematic, no people, no text, no letters, no watermark, "
    "no logos",
    "vertical 9:16 an empty straight desert road stretching to the horizon "
    "under a white-hot sun, faint heat haze, quiet desolate mood, "
    "cinematic, photorealistic, no people, no text, no letters, "
    "no watermark, no logos",
]
AI_SEEDS = [2026120535, 2026120536, 2026120537, 2026120538, 2026120539,
            2026120540]

SCENES = [
    {"narr": "A dry road can look covered in water. The road is dry.",
     "big": "Dry road", "sub": "Looks wet", "src": "Source: Hong Kong Observatory",
     "captions": ["Dry road", "Looks wet"]},
    {"narr": "Hong Kong Observatory says the water is an inverted image of the sky above the hot ground.",
     "big": "Not water", "sub": "Inverted sky", "src": "Source: Hong Kong Observatory",
     "captions": ["Not water", "Inverted sky — HKO"]},
    {"narr": "Florida State's optics site says hot air near the road bends light from the sky up toward your eyes.",
     "big": "Light bends up", "sub": "Hot air near road", "src": "Source: FSU Optics",
     "captions": ["Light bends up", "Hot air — FSU"]},
    {"narr": "Harvard's hot-road demo shows light bent so much by a temperature gradient that it appears reflected.",
     "big": "Appears reflected", "sub": "Harvard demo", "src": "Source: Harvard",
     "captions": ["Appears reflected", "Harvard demo"]},
    {"narr": "What we can say: that shimmer is displaced skylight.",
     "big": "We can say", "sub": "Displaced skylight", "src": "Sources: HKO / FSU / Harvard",
     "captions": ["We can say", "Displaced skylight"]},
    {"narr": "What we cannot say: the road's exact temperature. Our checked sources give no field value. A dry road can look wet.",
     "big": "We cannot say", "sub": "Road temperature: not checked", "src": "Evidence limit",
     "captions": ["Not in sources", "Road temperature"]},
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
        SCENES, "hot_road_mirage", speed=SPEED, force=force)
    sp.make_srt(SCENES, starts, duration, OUT / "hot_road_mirage.srt")
    lengths = sp.check_scene_lengths(starts, duration)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"hot_road_mirage_overlay{i + 1}.png"
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        out_clip = OUT / f"hot_road_mirage_scene{i + 1}.mp4"
        sp.render_scene(clips[i], overlay, lengths[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "hot_road_mirage.mp4"
    sp.mux_final(scene_videos, audio, final,
                 list_path=OUT / "hot_road_mirage_list.txt")
    print("VIDEO", final)
    sp.report_audio(SCENES, starts, duration, lengths)


if __name__ == "__main__":
    if "--prepare-fallback" in sys.argv:
        prepare_fallback()
    elif "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = sp.make_audio(
            SCENES, "hot_road_mirage", speed=SPEED,
            force="--force-audio" in sys.argv)
        sp.report_audio(SCENES, starts, duration,
                        sp.scene_lengths(starts, duration))
        sp.check_duration(duration)
    else:
        build(force="--force-audio" in sys.argv)
