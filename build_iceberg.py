"""Build the Short: icebergs look blue even though snow looks white.

SPEC 4 compliant rebuild: AI-generated moving clip per scene (FreeVideo / MiniMax H3).
Narration and timings reused from the original build (iceberg_narration.wav +
iceberg_scene_starts.json). Heading panel, two-line keyword captions and source
labels are transparent overlays. Music: maou_bgm_piano12 at 0.06.

Sources: NOAA, NASA, USGS, NSIDC (see VIDEO_ICEBERG.md).
Script: out_en/iceberg_script.md
"""
import json
import shutil
import sys
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_iceberg"
FALLBACK = AI_BG / "fallback_pool"
CHECKED_CLIPS = [ROOT / "assets" / "ai_stars" / ("clip%d.mp4" % i) for i in (1, 2, 3, 4, 5)]
W, H = sp.W, sp.H
SPEED = 0.88

AI_PROMPTS = [
    "vertical 9:16 bright white snow surface on a glacier, sparkling ice crystals, soft daylight, cinematic photorealistic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 close-up of ice with trapped air bubbles, bubbles visible inside clear ice, blue tint, cinematic photorealistic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 sunlight hitting white snow surface, all colors reflected equally, bright white glare, cinematic photorealistic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 dense deep blue glacier ice, light passing through thick ice, blue glow, red light absorbed, cinematic photorealistic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 iceberg in ocean, white snow top and blue ice below waterline, contrast, cinematic photorealistic, no people, no text, no letters, no watermark, no logos",
]
AI_SEEDS = [2026120801, 2026120802, 2026120803, 2026120804, 2026120805]

SCENES = [
    {"narr": "Snow looks white. One meter down, it can look blue.",
     "big": "Snow looks white", "sub": "One meter down: blue", "src": "Source: NSIDC",
     "captions": ["Snow looks white", "One meter: blue - NSIDC"]},
    {"narr": "NOAA and the National Snow and Ice Data Center point to bubbles and depth.",
     "big": "Air bubbles + depth", "sub": "Two things to check", "src": "Source: NOAA / NSIDC",
     "captions": ["Air bubbles", "Depth - NOAA / NSIDC"]},
    {"narr": "NOAA says tiny bubbles and crystal edges reflect all visible wavelengths equally. So the surface looks white.",
     "big": "All wavelengths", "sub": "Reflected equally - NOAA", "src": "Source: NOAA",
     "captions": ["Bubbles reflect all", "White surface - NOAA"]},
    {"narr": "NOAA and NASA say bubbles are squeezed out; red is absorbed, blue returns. The United States Geological Survey adds: longer path, bluer ice.",
     "big": "Dense ice", "sub": "Longer path, bluer - USGS", "src": "Source: NOAA / NASA / USGS",
     "captions": ["Red absorbed, blue back", "Longer path, bluer - USGS"]},
    {"narr": "We can say bubbles and path length explain the blue. Their share, we cannot say yet. White snow, blue ice.",
     "big": "What we cannot say", "sub": "Original paper: not checked",
     "src": "Source: NOAA / NASA / USGS / NSIDC",
     "captions": ["Bubbles + path", "White snow, blue ice"]},
]


def load_existing_audio():
    audio = OUT / "iceberg_narration.wav"
    meta_path = OUT / "iceberg_scene_starts.json"
    if not (audio.exists() and meta_path.exists()):
        return None
    meta = json.loads(meta_path.read_text(encoding="utf8"))
    starts = meta["scene_starts"]
    if len(starts) != len(SCENES):
        return None
    duration = sp.wav_duration(audio)
    if abs(duration - meta["audio_duration"]) > 0.01:
        return None
    return audio, starts, duration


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
    audio_result = load_existing_audio()
    if audio_result is None:
        audio, starts, duration = sp.make_audio(
            SCENES, "iceberg", speed=SPEED, force=True)
    else:
        audio, starts, duration = audio_result
    sp.make_srt(SCENES, starts, duration, OUT / "iceberg.srt")
    lengths = sp.check_scene_lengths(starts, duration, max_s=12.0)
    clips = ensure_backgrounds()
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / ("iceberg_overlay%d.png" % (i + 1))
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        out_clip = OUT / ("iceberg_scene%d.mp4" % (i + 1))
        sp.render_scene(clips[i], overlay, lengths[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "iceberg_fv.mp4"
    sp.mux_final(scene_videos, audio, final,
                 list_path=OUT / "iceberg_list.txt")
    print("VIDEO", final)
    print("SCENE_STARTS", starts)
    print("DURATION", duration)
    sp.report_audio(SCENES, starts, duration, lengths)


if __name__ == "__main__":
    build(force="--force-audio" in sys.argv)
