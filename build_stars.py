r"""Build the Short: stars hidden in the daytime.

Rebuilt 2026-12-05 for SPEC §4 compliance: one perceptually different
AI-generated moving clip per scene (FreeVideo / MiniMax H3), serialized
through ``background_generator``; ``bgN.png`` files are gate samples only
and are never the background. The previous build drew every frame with
Pillow diagrams, which the 2026-11-29 audit ruled out (backgrounds must
be AI-generated). Heading panel, two-line keyword captions and source
labels are transparent overlays. Music: 魔王魂 BGM at canonical mix.

Narration: local Kokoro-82M ``af_heart``, synthesized per scene
(scenes and SPEED unchanged from the diagram build).

Sources re-opened directly with `read` on 2026-11-28; all five quotes confirmed:
  NASA (APOD) https://science.nasa.gov/image-article/apod-2000-november-06-heaven-on-earth/
  NASA (APOD) https://science.nasa.gov/image-article/apod-2000-july-25-why-stars-twinkle/
  NASA Night Sky Network https://science.nasa.gov/solar-system/skywatching/night-sky-network/augusts-night-sky-notes-the-great-rift/
  NASA Night Sky Network https://science.nasa.gov/solar-system/skywatching/night-sky-network/weird-ways-to-observe-the-moon/
  Astronomical Society of the Pacific (hosted by NASA JPL Night Sky Network)
      https://nightsky.jpl.nasa.gov/media/documents/resources/BigAstronomyBLVManual2023.pdf
Script: out_en/stars_script.md

Commands (from the repo root):
  python build_stars.py --prepare-fallback
  python build_stars.py --generate-bg
  python build_stars.py --audio-check
  python build_stars.py
"""
import json
import shutil
import sys
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_stars"
FALLBACK = AI_BG / "fallback_pool"
# Last-resort moving AI clips from earlier compliant builds, one per scene
# so a partial generation failure can never reuse the same clip twice.
CHECKED_CLIPS = [ROOT / "assets" / "ai_rainbow" / f"clip{i}.mp4"
                 for i in (3, 4, 5, 6, 7)]
W, H = sp.W, sp.H

AI_PROMPTS = [
    "vertical 9:16 split composition, left half a starry night sky full of "
    "stars, right half a bright blue daytime sky with a pale sun, clean "
    "vertical divide, cinematic, no people, no text, no letters, "
    "no watermark, no logos",
    "vertical 9:16 sun rising over a distant horizon at dawn, bright warm "
    "light scattering across a blue sky, last faint stars fading, "
    "cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 bright blue daytime sky seen from the ground, a few "
    "tiny faint stars barely visible as pinpoints of light, washed out by "
    "daylight, cinematic, no people, no text, no letters, no watermark, "
    "no logos",
    "vertical 9:16 astronomical telescope on a tripod aimed at a fading "
    "dusk sky, first faint stars emerging as light fades, cool blue tones, "
    "cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 wide starry night sky, a single bright planet low on the "
    "horizon, calm dark mood, cinematic, photorealistic, "
    "no people, no text, no letters, no watermark, no logos",
]
AI_SEEDS = [2026120506, 2026120507, 2026120508, 2026120509, 2026120510]

SCENES = [
    {"narr": "Stars appear at night. At noon, only the Sun and a blue sky.",
     "big": "Stars at night", "sub": "One Sun at noon", "src": "Observation",
     "captions": ["Stars at night", "One Sun at noon"]},
    {"narr": "NASA says at sunrise, night-sky objects grow less bright than scattered sunlight. They fade from view.",
     "big": "Scattered sunlight", "sub": "Night sky fades", "src": "Source: NASA",
     "captions": ["Scattered sunlight — NASA", "Night sky fades"]},
    {"narr": "NASA says to our eyes, stars are tiny points of light. A bright daytime background hides them.",
     "big": "Stars: points", "sub": "Lost in bright sky", "src": "Source: NASA",
     "captions": ["Stars: points of light — NASA", "Lost in bright sky"]},
    {"narr": "NASA says dark adaptation takes time; bright light ruins night vision. The daytime sky outshines the stars.",
     "big": "Dark adaptation", "sub": "Bright light spoils it", "src": "Source: NASA",
     "captions": ["Dark adaptation — NASA", "Bright light spoils it"]},
    {"narr": "We can say light hides stars. How many at twilight, we cannot say yet. Night: stars. Day: one.",
     "big": "What we cannot say", "sub": "Original paper: not checked", "src": "Editorial note",
     "captions": ["Twilight count: cannot say yet", "Night: stars. Day: one."]},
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
        SCENES, "stars", speed=sp.SPEED, force=force)
    sp.make_srt(SCENES, starts, duration, OUT / "stars.srt")
    lengths = sp.check_scene_lengths(starts, duration)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"stars_overlay{i + 1}.png"
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        out_clip = OUT / f"stars_scene{i + 1}.mp4"
        sp.render_scene(clips[i], overlay, lengths[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "stars.mp4"
    sp.mux_final(scene_videos, audio, final,
                 list_path=OUT / "stars_list.txt")
    print("VIDEO", final)
    sp.report_audio(SCENES, starts, duration, lengths)


if __name__ == "__main__":
    if "--prepare-fallback" in sys.argv:
        prepare_fallback()
    elif "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = sp.make_audio(
            SCENES, "stars", speed=sp.SPEED,
            force="--force-audio" in sys.argv)
        sp.report_audio(SCENES, starts, duration,
                        sp.scene_lengths(starts, duration))
        sp.check_duration(duration)
    else:
        build(force="--force-audio" in sys.argv)
