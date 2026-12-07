"""Build the Short: Testing Faraday's 1836 Cage (airplanes + lightning).

AI-generated moving clip per scene (FreeVideo / MiniMax H3).
Narration: local Kokoro-82M af_heart.

Script: out_en/plane_lightning_script.md
"""
import json
import shutil
import sys
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_plane_lightning"
FALLBACK = AI_BG / "fallback_pool"
CHECKED_CLIPS = [ROOT / "assets" / "ai_stars" / ("clip%d.mp4" % i) for i in (1, 2, 3, 4, 5)]
W, H = sp.W, sp.H
SPEED = 1.0

AI_PROMPTS = [
    "vertical 9:16 commercial airplane flying through dark storm clouds with distant lightning, cinematic photorealistic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 cutaway diagram style airplane cabin with glowing metal shell, electricity on the outside, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 close-up of metal aircraft fuselage with electrical current flowing around the outside, dark storm background, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 aircraft avionics equipment with protective metal shielding, cockpit instruments, cinematic photorealistic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 airplane emerging from storm into clear sky, calm blue, cinematic photorealistic, no people, no text, no letters, no watermark, no logos",
]
AI_SEEDS = [2026121101, 2026121102, 2026121103, 2026121104, 2026121105]

SCENES = [
    {"narr": "Lightning can strike an airplane. The Faraday cage effect helps protect the people inside.",
     "big": "Strikes a plane", "sub": "passengers protected", "src": "Source: Wikipedia (Faraday cage)",
     "captions": ["Strikes a plane", "passengers protected"]},
    {"narr": "In physics, the passenger cabin acts like a Faraday cage. The charge stays on the outside.",
     "big": "Cabin = Faraday cage", "sub": "Source: Wikipedia", "src": "Source: Wikipedia (Faraday cage)",
     "captions": ["Cabin = Faraday cage", "Source: Wikipedia"]},
    {"narr": "The metal shell conducts the current around the outside of the cabin, keeping the interior field low.",
     "big": "Current stays outside", "sub": "interior field low", "src": "Source: Wikipedia (Faraday cage)",
     "captions": ["Current stays outside", "interior field low"]},
    {"narr": "Wikipedia says aircraft electronics also use Faraday cages, to keep signals free of interference.",
     "big": "Protects signals", "sub": "from interference - Wikipedia", "src": "Source: Wikipedia (Faraday cage)",
     "captions": ["Protects signals", "from interference - Wikipedia"]},
    {"narr": "We can say the shell shields the cabin. What happens inside a specific strike, we cannot say.",
     "big": "Shields cabin", "sub": "specific strike varies", "src": "Note: general principle, not a specific incident",
     "captions": ["Shields cabin", "specific strike varies"]},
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
        SCENES, "plane_lightning", speed=SPEED, force=force)
    sp.make_srt(SCENES, starts, duration, OUT / "plane_lightning.srt")
    lengths = sp.check_scene_lengths(starts, duration)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / ("plane_lightning_overlay%d.png" % (i + 1))
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        out_clip = OUT / ("plane_lightning_scene%d.mp4" % (i + 1))
        sp.render_scene(clips[i], overlay, lengths[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "plane_lightning.mp4"
    sp.mux_final(scene_videos, audio, final,
                 list_path=OUT / "plane_lightning_list.txt")
    print("VIDEO", final)
    print("SCENE_STARTS", starts)
    print("DURATION", duration)
    sp.report_audio(SCENES, starts, duration, lengths)


if __name__ == "__main__":
    build(force="--force-audio" in sys.argv)
