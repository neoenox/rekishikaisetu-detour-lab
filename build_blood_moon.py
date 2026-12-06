r"""Build the Short: a total lunar eclipse turns the Moon red.

Rebuilt 2026-12-04 for SPEC §4 compliance: one perceptually different
AI-generated moving clip per scene (FreeVideo / MiniMax H3), serialized
through ``background_generator``; ``bgN.png`` files are gate samples only
and are never the background. The previous build reused ``ocean2500/moon``
clip2/3 across scenes and applied a red ``colorchannelmixer`` grade; the
grade is dropped because the new prompts request the eclipsed red Moon
directly. Heading panel, two-line keyword captions and source labels are
transparent overlays. Music: 魔王魂 BGM at canonical mix, not synthetic.

Narration: local Kokoro-82M ``af_heart`` (unchanged scenes, SPEED 0.88).

Sources opened and read on 2026-11-27:
  ESA  https://www.esa.int/ESA_Multimedia/Images/2026/05/Lunar_eclipse
  NASA https://science.nasa.gov/solar-system/moon/what-you-need-to-know-about-the-nov-2022-lunar-eclipse/
  NASA https://science.nasa.gov/moon/eclipses/
Script: out_en/blood_moon_script.md

Commands (from the repo root):
  python build_blood_moon.py --prepare-fallback
  python build_blood_moon.py --generate-bg
  python build_blood_moon.py --audio-check
  python build_blood_moon.py
"""
import json
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_blood_moon"
FALLBACK = AI_BG / "fallback_pool"
# Last-resort moving AI clips from earlier compliant builds, one per scene
# so a partial generation failure can never reuse the same clip twice.
CHECKED_CLIPS = [ROOT / "assets" / "ai_rainbow" / f"clip{i}.mp4"
                 for i in (1, 2, 3, 4, 5)]
W, H = sp.W, sp.H
SPEED = 0.88

AI_PROMPTS = [
    "vertical 9:16 total lunar eclipse, deep red blood moon rising above a "
    "dark horizon at night, thin clouds at the edge, cinematic, "
    "photorealistic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 view from deep space of Sun, Earth and Moon aligned in a "
    "straight line during a lunar eclipse, Earth's dark shadow cone reaching "
    "the Moon, faint blue Earth glow, cinematic, no people, no text, "
    "no letters, no watermark, no logos",
    "vertical 9:16 close view of sunlight bending through the thin glowing "
    "rim of Earth's atmosphere at the edge of the planet, warm red-orange "
    "light refracting around the curve, dark space background, cinematic, "
    "no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 vivid red sunset over a calm ocean horizon, the sun a "
    "flattened red disk half sunk below the water, orange and crimson sky, "
    "silhouette of distant waves, cinematic, no people, no text, "
    "no letters, no watermark, no logos",
    "vertical 9:16 quiet night sky, the eclipsed moon slowly emerging from "
    "Earth's shadow, partial red lunar disk in dark clouds, calm unresolved "
    "mood, cinematic, photorealistic, no people, no text, no letters, "
    "no watermark, no logos",
]
AI_SEEDS = [2026120501, 2026120502, 2026120503, 2026120504, 2026120505]

SCENES = [
    {"narr":"A total lunar eclipse often lasts an hour or longer. Yet the Moon turns red, not black.","big":"Hour or longer","sub":"Red, not black","src":"Source: ESA","captions":["Hour or longer — ESA","Red, not black"]},
    {"narr":"The European Space Agency says Earth passes between the Sun and Moon. The Moon sits fully inside Earth's umbra.","big":"Earth in between","sub":"Moon inside the umbra","src":"Source: ESA","captions":["Earth between Sun and Moon","Umbra — ESA"]},
    {"narr":"NASA: the only sunlight reaching the Moon goes through Earth's atmosphere. Blue scatters; red passes through.","big":"Atmosphere filter","sub":"Blue scatters, red passes","src":"Source: NASA","captions":["Atmosphere filters light — NASA","Blue scatters, red passes"]},
    {"narr":"NASA says the same effect makes sunsets red. All the world's sunrises and sunsets fall on the Moon.","big":"Sunset red","sub":"All sunsets on the Moon","src":"Source: NASA","captions":["Sunset red — NASA","All sunsets on the Moon"]},
    {"narr":"We can say the red is filtered sunlight. How deep the red gets, we cannot say yet. Red, not black.","big":"What we cannot say","sub":"Original paper: not checked","src":"Source: NASA / ESA","captions":["Filtered sunlight","Shade: cannot say yet"]},
]


def make_overlay(scene, path):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([70, 110, W - 70, 430], radius=36, fill=(35, 8, 12, 205))
    d.text((110, 150), scene["big"], font=sp.font(76, "Bold"), fill=(255, 255, 255, 255))
    d.text((110, 270), scene["sub"], font=sp.font(42, "Regular"), fill=(255, 220, 220, 255))
    d.text((110, 350), scene["src"], font=sp.font(32, "Regular"), fill=(245, 190, 190, 255))
    d.rectangle([0, 1480, W, 1790], fill=(28, 4, 10, 215))
    y = 1515
    for line in scene["captions"][:2]:
        box = d.textbbox((0, 0), line, font=sp.font(58, "Medium"))
        x = (W - (box[2] - box[0])) / 2 - box[0]
        d.text((x, y), line, font=sp.font(58, "Medium"), fill=(255, 255, 255, 255))
        y += 72
    d.text((70, 1690), "THE DETOUR LAB", font=sp.font(32, "Regular"), fill=(255, 255, 255, 255))
    img.save(path)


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
        SCENES, "blood_moon", speed=SPEED, force=force)
    sp.make_srt(SCENES, starts, duration, OUT / "blood_moon.srt")
    lengths = sp.check_scene_lengths(starts, duration)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"blood_moon_overlay{i + 1}.png"
        make_overlay(scene, overlay)
        out_clip = OUT / f"blood_moon_scene{i + 1}.mp4"
        sp.render_scene(clips[i], overlay, lengths[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "blood_moon.mp4"
    sp.mux_final(scene_videos, audio, final,
                 list_path=OUT / "blood_moon_list.txt")
    print("VIDEO", final)
    sp.report_audio(SCENES, starts, duration, lengths)


if __name__ == "__main__":
    if "--prepare-fallback" in sys.argv:
        prepare_fallback()
    elif "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = sp.make_audio(
            SCENES, "blood_moon", speed=SPEED,
            force="--force-audio" in sys.argv)
        sp.report_audio(SCENES, starts, duration,
                        sp.scene_lengths(starts, duration))
        sp.check_duration(duration)
    else:
        build(force="--force-audio" in sys.argv)
