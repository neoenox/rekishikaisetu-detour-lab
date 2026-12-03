"""Build the Short: a total lunar eclipse turns the Moon red.

Follows the build_moon.py pattern: Kokoro af_heart narration, existing
FreeVideo Moon clips with a restrained ffmpeg red tint, Pillow keyword
overlays, ffmpeg concat, 魔王魂 BGM and a full-narration SRT.

Sources opened and read on 2026-11-27:
  ESA  https://www.esa.int/ESA_Multimedia/Images/2026/05/Lunar_eclipse
  NASA https://science.nasa.gov/solar-system/moon/what-you-need-to-know-about-the-nov-2022-lunar-eclipse/
  NASA https://science.nasa.gov/moon/eclipses/
Script: out_en/blood_moon_script.md
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
FVF = ROOT / "assets" / "ocean2500" / "moon"
SPEED = 0.88

# Red colour grade on the AI-generated Moon clips so the Moon reads as eclipsed; disclosed in the description.
TINT = "colorchannelmixer=rr=1.0:gg=0.48:bb=0.30,eq=saturation=0.95,format=yuv420p"

SCENES = [
    {"narr":"A total lunar eclipse often lasts an hour or longer. Yet the Moon turns red, not black.","big":"Hour or longer","sub":"Red, not black","src":"Source: ESA","clip":2,"captions":["Hour or longer — ESA","Red, not black"]},
    {"narr":"The European Space Agency says Earth passes between the Sun and Moon. The Moon sits fully inside Earth's umbra.","big":"Earth in between","sub":"Moon inside the umbra","src":"Source: ESA","clip":3,"captions":["Earth between Sun and Moon","Umbra — ESA"]},
    {"narr":"NASA: the only sunlight reaching the Moon goes through Earth's atmosphere. Blue scatters; red passes through.","big":"Atmosphere filter","sub":"Blue scatters, red passes","src":"Source: NASA","clip":2,"captions":["Atmosphere filters light — NASA","Blue scatters, red passes"]},
    {"narr":"NASA says the same effect makes sunsets red. All the world's sunrises and sunsets fall on the Moon.","big":"Sunset red","sub":"All sunsets on the Moon","src":"Source: NASA","clip":3,"captions":["Sunset red — NASA","All sunsets on the Moon"]},
    {"narr":"We can say the red is filtered sunlight. How deep the red gets, we cannot say yet. Red, not black.","big":"What we cannot say","sub":"Original paper: not checked","src":"Source: NASA / ESA","clip":2,"captions":["Filtered sunlight","Shade: cannot say yet"]},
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


def build():
    audio, starts, duration = sp.make_audio(SCENES, "blood_moon", speed=SPEED)
    sp.make_srt(SCENES, starts, duration, OUT / "blood_moon.srt")
    ends = list(starts[1:]) + [duration]
    sp.check_scene_lengths(starts, duration)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"blood_moon_overlay{i + 1}.png"
        make_overlay(scene, overlay)
        clip = FVF / f"clip{scene['clip']}.mp4"
        out_clip = OUT / f"blood_moon_scene{i + 1}.mp4"
        sp.render_scene(clip, overlay, ends[i] - starts[i], out_clip,
                        extra_vf=TINT)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "blood_moon_fv.mp4"
    sp.mux_final(scene_videos, audio, final,
                 list_path=OUT / "blood_moon_list.txt")
    print("VIDEO", final)


if __name__ == "__main__":
    build()
