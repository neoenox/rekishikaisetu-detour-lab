"""Build the Short: over 440 atmospheres on a submarine window.

AI-generated moving clip per scene (FreeVideo / MiniMax H3).
Narration: local Kokoro-82M af_heart.

Script: out_en/submarine_window_script.md
"""
import json
import shutil
import sys
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_submarine_window"
FALLBACK = AI_BG / "fallback_pool"
CHECKED_CLIPS = [ROOT / "assets" / "ai_stars" / ("clip%d.mp4" % i) for i in (1, 2, 3, 4, 5)]
W, H = sp.W, sp.H
SPEED = 1.15  # raised from default 0.88 to fit 30-45 s

AI_PROMPTS = [
    "vertical 9:16 deep ocean water, dark blue, pressure gauge reading extreme, cinematic photorealistic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 ocean surface at sea level, sunlight on water, calm blue sea, cinematic photorealistic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 titanium sphere pressure hull of a deep-sea submersible, thick metal, industrial, cinematic photorealistic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 deep-sea submersible viewport window, thick frame, ocean outside, cinematic photorealistic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 split composition: submersible window on left, data panel showing pressure on right, deep ocean background, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 deep ocean at 4500 meters, darkness, faint submersible silhouette, atmospheric, cinematic photorealistic, no people, no text, no letters, no watermark, no logos",
]
AI_SEEDS = [2026120901, 2026120902, 2026120903, 2026120904, 2026120905, 2026120906]

SCENES = [
    {"narr": "At 4,500 meters down, water pushes with over 440 atmospheres on every window. NOAA says one atmosphere per 33 feet.",
     "big": "440+ atm", "sub": "at 4,500 m (calculated)", "src": "Source: NOAA",
     "captions": ["440+ atm", "at 4,500 m (calculated)"]},
    {"narr": "NOAA says the deeper you go, the greater the hydrostatic pressure. At sea level, air presses at 14.7 pounds per square inch.",
     "big": "14.7 psi", "sub": "at sea level - NOAA", "src": "Source: NOAA",
     "captions": ["14.7 psi", "at sea level - NOAA"]},
    {"narr": "Alvin's pressure hull is 2-inch titanium. Wikipedia says it has five viewports and is rated for over 6,000 meters.",
     "big": "2-inch titanium", "sub": "5 viewports - Wikipedia", "src": "Source: Wikipedia (DSV Alvin)",
     "captions": ["2-inch titanium", "5 viewports - Wikipedia"]},
    {"narr": "Wikipedia says the plug hatch is held in place by the water pressure above it, pushing it into the hull like a cork.",
     "big": "Held by water pressure", "sub": "plug hatch - Wikipedia", "src": "Source: Wikipedia (DSV Alvin)",
     "captions": ["Held by water pressure", "plug hatch - Wikipedia"]},
    {"narr": "We can say pressure holds the window. How thick the viewports are, we cannot say yet.",
     "big": "Can say: pressure holds", "sub": "Cannot say: viewport thickness", "src": "Editorial note",
     "captions": ["Can say: pressure holds", "Cannot say: viewport thickness"]},
    {"narr": "The window stays because the ocean holds it. The hull is 2-inch titanium. The ocean is the clamp.",
     "big": "Ocean holds it", "sub": "2-inch titanium", "src": "Source: NOAA / Wikipedia",
     "captions": ["Ocean holds it", "2-inch titanium"]},
]


def prepare_fallback():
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
    from background_generator import generate_backgrounds
    entries = generate_backgrounds(AI_PROMPTS, AI_SEEDS, AI_BG, sp.ffmpeg(),
                                   fallback_pool=FALLBACK, frame_seconds=1.0)
    for e in entries:
        print("BG", e["index"], e.get("source"), e.get("error") or "")
    return entries


def ensure_backgrounds():
    clips = sp.check_background_gate(AI_BG, len(SCENES))
    record_path = AI_BG / "generation_record.json"
    recorded = {}
    if record_path.is_file():
        for entry in json.loads(record_path.read_text(encoding="utf8")).get("entries", []):
            if entry.get("clip"):
                recorded[entry["index"]] = Path(entry["clip"])
    used_sources = set()
    for i in range(1, len(SCENES) + 1):
        target = AI_BG / ("clip%d.mp4" % i)
        if target.is_file():
            continue
        source = recorded.get(i)
        if source is None or not source.is_file() or source.resolve() in used_sources:
            source = next((c for c in CHECKED_CLIPS
                           if c.is_file() and c.resolve() not in used_sources), None)
        if source is None:
            raise FileNotFoundError("no moving background available for scene %d" % i)
        shutil.copyfile(source, target)
        used_sources.add(source.resolve())
        print("SCENE_CLIP", i, source.name)
    return clips


def build(force=False):
    clips = ensure_backgrounds()
    audio, starts, duration = sp.make_audio(
        SCENES, "submarine_window", speed=SPEED, force=force)
    sp.make_srt(SCENES, starts, duration, OUT / "submarine_window.srt")
    lengths = sp.check_scene_lengths(starts, duration, max_s=10.0)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / ("submarine_window_overlay%d.png" % (i + 1))
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        out_clip = OUT / ("submarine_window_scene%d.mp4" % (i + 1))
        sp.render_scene(clips[i], overlay, lengths[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "submarine_window.mp4"
    sp.mux_final(scene_videos, audio, final,
                 list_path=OUT / "submarine_window_list.txt")
    print("VIDEO", final)
    print("SCENE_STARTS", starts)
    print("DURATION", duration)
    sp.report_audio(SCENES, starts, duration, lengths)


if __name__ == "__main__":
    if "--prepare-fallback" in sys.argv:
        prepare_fallback()
    elif "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = sp.make_audio(
            SCENES, "submarine_window", speed=SPEED,
            force="--force-audio" in sys.argv)
        sp.report_audio(SCENES, starts, duration,
                        sp.scene_lengths(starts, duration))
        sp.check_duration(duration)
    else:
        build(force="--force-audio" in sys.argv)
