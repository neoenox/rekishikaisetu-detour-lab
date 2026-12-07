"""Build the Short: lightning hits the same spot more than once.

25-28 s Ask Studio format test (recorded exception in SPEC section 3).
AI-generated moving clip per scene (FreeVideo / MiniMax H3).
Narration: local Kokoro-82M af_heart.

Script: out_en/lightning_repeat_script.md
"""
import json
import shutil
import sys
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_lightning_repeat"
FALLBACK = AI_BG / "fallback_pool"
CHECKED_CLIPS = [ROOT / "assets" / "ai_stars" / ("clip%d.mp4" % i) for i in (1, 2, 3, 4, 5)]
W, H = sp.W, sp.H
SPEED = 1.0

AI_PROMPTS = [
    "vertical 9:16 storm clouds with a single lightning bolt striking a city skyline at night, cinematic photorealistic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 close-up of a lightning bolt hitting a tall tower, bright flash, dark sky, cinematic photorealistic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 tall skyscraper during a thunderstorm, upward lightning channel from the spire, cinematic photorealistic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 wet ground and metal pipes during a storm, puddles reflecting lightning, cinematic photorealistic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 dark storm clouds clearing after lightning, calm night sky, cinematic photorealistic, no people, no text, no letters, no watermark, no logos",
]
AI_SEEDS = [2026121001, 2026121002, 2026121003, 2026121004, 2026121005]

SCENES = [
    {"narr": "Lightning never strikes the same place twice. NOAA says that is wrong.",
     "big": "Never strikes twice?", "sub": "NOAA: wrong", "src": "Source: NOAA NSSL",
     "captions": ["Never strikes twice?", "NOAA: wrong"]},
    {"narr": "NOAA says it hits the same spot, or almost the same spot, more than once.",
     "big": "Same spot", "sub": "same or almost same spot - NOAA", "src": "Source: NOAA NSSL",
     "captions": ["Same spot", "same or almost same spot - NOAA"]},
    {"narr": "Taller objects are more likely to send up a channel that meets the downward flash. So some sites get hit again.",
     "big": "Taller object", "sub": "more likely - NOAA", "src": "Source: NOAA NSSL",
     "captions": ["Taller object", "more likely - NOAA"]},
    {"narr": "Ground moisture or metal pipes also draw strikes. Still, we cannot predict the exact next spot.",
     "big": "Other factors", "sub": "moisture & metal - NOAA", "src": "Source: NOAA NSSL",
     "captions": ["Other factors", "moisture & metal - NOAA"]},
    {"narr": "So the old saying is a myth. Any spot can be struck again.",
     "big": "Old saying = myth", "sub": "can be struck again", "src": "Source: NOAA NSSL",
     "captions": ["Old saying = myth", "can be struck again"]},
]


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
        SCENES, "lightning_repeat", speed=SPEED, force=force)
    sp.make_srt(SCENES, starts, duration, OUT / "lightning_repeat.srt")
    lengths = sp.check_scene_lengths(starts, duration)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / ("lightning_repeat_overlay%d.png" % (i + 1))
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        out_clip = OUT / ("lightning_repeat_scene%d.mp4" % (i + 1))
        sp.render_scene(clips[i], overlay, lengths[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration, min_s=25.0, max_s=28.0)  # Ask Studio test exception
    final = OUT / "lightning_repeat.mp4"
    sp.mux_final(scene_videos, audio, final,
                 list_path=OUT / "lightning_repeat_list.txt")
    print("VIDEO", final)
    print("SCENE_STARTS", starts)
    print("DURATION", duration)
    sp.report_audio(SCENES, starts, duration, lengths)


if __name__ == "__main__":
    build(force="--force-audio" in sys.argv)
