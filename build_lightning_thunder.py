r"""Build the Short: lightning beats its thunder to you.

Rebuilt 2026-12-05 for SPEC §4 compliance: one perceptually different
AI-generated moving clip per scene (FreeVideo / MiniMax H3), serialized
through ``background_generator``; ``bgN.png`` files are gate samples only
and are never the background. The previous build extracted six frames
from a single AI clip (``lightning_source.mp4``), which the tightened
rule rejects, and drew explanatory diagrams on top. Diagrams are dropped;
overlays are the standard chrome panel, captions and source labels.
Music: 魔王魂 BGM at canonical mix.

Narration: local Kokoro-82M ``af_heart``, synthesized per scene (same
text and SPEED 0.9 as the reviewed script). Scene bounds are relaxed to
2.8-9.5 s for this episode: the four-word closing line runs 2.9 s
(same exception style as ``build_dark_sky.py``).

Sources: out_en/lightning_thunder_script.md (NOAA, NASA — opened and read
during the original research pass).

Commands (from the repo root):
  python build_lightning_thunder.py --prepare-fallback
  python build_lightning_thunder.py --generate-bg
  python build_lightning_thunder.py --audio-check
  python build_lightning_thunder.py
"""
import json
import shutil
import sys
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_lightning_thunder"
FALLBACK = AI_BG / "fallback_pool"
# Last-resort moving AI clips from earlier compliant builds, one per scene
# so a partial generation failure can never reuse the same clip twice.
CHECKED_CLIPS = [ROOT / "assets" / "ai_rainbow" / f"clip{i}.mp4"
                 for i in (1, 2, 3, 4, 5, 6, 7)]
W, H = sp.W, sp.H
SPEED = 0.9

AI_PROMPTS = [
    "vertical 9:16 a powerful lightning bolt striking the horizon at night, "
    "intense white flash illuminating dark storm clouds, cinematic, "
    "no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 lightning flash frozen in a night sky, the bolt a "
    "blinding instant of light inside towering storm clouds, cinematic, "
    "no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 lightning bolt hitting the ground, a shockwave of dust "
    "and debris exploding outward at the strike point, dramatic, cinematic, "
    "no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 dark storm clouds at dusk with distant lightning "
    "flickers deep inside, rain shafts in the distance, moody, cinematic, "
    "no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 a single bright lightning flash over a distant city "
    "skyline at night, brief illumination then darkness, cinematic, "
    "no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 heavy storm clouds rolling slowly across a dark sky, "
    "muted grey and deep blue tones, no lightning visible yet, "
    "cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 one isolated lightning strike over a dark open sea at "
    "night, the flash reflecting briefly on black water, cinematic, "
    "no people, no text, no letters, no watermark, no logos",
]
AI_SEEDS = [2026120528, 2026120529, 2026120530, 2026120531, 2026120532,
            2026120533, 2026120534]

SCENES = [
    {"narr": "Lightning can heat air to 30,000 degrees Celsius, yet its flash reaches you before its thunder.",
     "big": "30,000°C air", "sub": "Flash before thunder", "src": "Source: NOAA / NASA",
     "captions": ["30,000°C air", "Flash before thunder"]},
    {"narr": "NASA says we see the flash immediately. Sound travels much slower.",
     "big": "Light: near-instant", "sub": "Sound: slower", "src": "Source: NASA Glenn",
     "captions": ["Light: near-instant", "Sound: slower"]},
    {"narr": "NOAA says thunder is the shock wave from that sudden heat. One strike, two signals.",
     "big": "Thunder = shock wave", "sub": "One strike, two signals", "src": "Source: NOAA JetStream",
     "captions": ["Thunder = shock wave", "NOAA JetStream"]},
    {"narr": "Count the gap: NOAA says sound goes about one mile every five seconds.",
     "big": "5 s per mile", "sub": "An approximation", "src": "Source: NOAA lesson",
     "captions": ["5 s per mile", "NOAA lesson"]},
    {"narr": "So the flash wins. We can say light is fast and sound is slow.",
     "big": "Flash wins", "sub": "What we can say", "src": "Source: NASA / NOAA",
     "captions": ["Flash wins", "What we can say"]},
    {"narr": "What is not in our sources: the exact speed of sound on your day. We did not check the original paper.",
     "big": "What we cannot say", "sub": "Original paper: not checked", "src": "Source: NASA / NOAA",
     "captions": ["Exact sound speed: not in sources", "Original paper: not checked"]},
    {"narr": "Flash first, thunder later.",
     "big": "Flash first", "sub": "Light beats sound", "src": "NASA / NOAA",
     "captions": ["Flash first", "Thunder later"]},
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
        SCENES, "lightning_thunder", speed=SPEED, force=force)
    sp.make_srt(SCENES, starts, duration, OUT / "lightning_thunder.srt")
    lengths = sp.check_scene_lengths(starts, duration,
                                     min_s=2.8, max_s=9.5)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"lightning_thunder_overlay{i + 1}.png"
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        out_clip = OUT / f"lightning_thunder_scene{i + 1}.mp4"
        sp.render_scene(clips[i], overlay, lengths[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "lightning_thunder.mp4"
    sp.mux_final(scene_videos, audio, final,
                 list_path=OUT / "lightning_thunder_list.txt")
    print("VIDEO", final)
    sp.report_audio(SCENES, starts, duration, lengths)


if __name__ == "__main__":
    if "--prepare-fallback" in sys.argv:
        prepare_fallback()
    elif "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = sp.make_audio(
            SCENES, "lightning_thunder", speed=SPEED,
            force="--force-audio" in sys.argv)
        sp.report_audio(SCENES, starts, duration,
                        sp.scene_lengths(starts, duration))
        sp.check_duration(duration)
    else:
        build(force="--force-audio" in sys.argv)
