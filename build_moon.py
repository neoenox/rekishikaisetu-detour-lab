"""Build the Short: why the Moon looks white when its surface is grey.

Reuses the Kokoro af_heart narration path, the FreeVideo background clips and
the two-line keyword caption layout from build_fv.py.

Sources opened and read on 2026-11-26:
  ESA  https://www.esa.int/ESA_Multimedia/Images/2021/09/Moon_facts_Colour
  NASA https://science.nasa.gov/moon/moonlight/
  NASA https://science.nasa.gov/mission/hubble/science/science-behind-the-discoveries/hubble-spectroscopy/
  NASA https://science.nasa.gov/solar-system/skywatching/night-sky-network/augusts-night-sky-notes-the-great-rift/
Script: out_en/moon_script.md
"""
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
FVF = ROOT / "assets" / "ocean2500" / "moon"
SPEED = 0.88

SCENES = [
    {"narr":"Moon rock is grey. Yet the Moon at night looks white.","big":"Grey rock","sub":"White Moon at night","src":"Source: ESA / NASA","clip":2,"captions":["Grey rock","White Moon at night"]},
    {"narr":"ESA says the ground is charcoal-grey, lit by reflected sunlight. NASA says white sunlight holds many colors.","big":"Charcoal-grey","sub":"Lit by reflected sunlight","src":"Source: ESA / NASA","clip":3,"captions":["Charcoal-grey — ESA","White light — NASA"]},
    {"narr":"NASA says only about one-tenth of sunlight comes back. That share still casts sharp shadows here.","big":"About 1/10","sub":"Enough for sharp shadows","src":"Source: NASA","clip":2,"captions":["About 1/10 — NASA","Sharp shadows on Earth"]},
    {"narr":"Our eyes need time to adjust to the dark. A full Moon washes out fainter views, NASA notes.","big":"Eyes adjust","sub":"Full Moon washes out","src":"Source: NASA","clip":3,"captions":["Eyes adjust to dark","Faint views washed out — NASA"]},
    {"narr":"We can say the white is brightness, not paint. The exact shade each person sees, we cannot say yet. Grey rock, white Moon.","big":"What we cannot say","sub":"Original paper: not checked","src":"Source: NASA / ESA","clip":2,"captions":["Brightness, not paint","Grey rock, white Moon"]},
]


def build():
    audio, starts, duration = sp.make_audio(SCENES, "moon", speed=SPEED)
    sp.make_srt(SCENES, starts, duration, OUT / "moon.srt")
    ends = list(starts[1:]) + [duration]
    sp.check_scene_lengths(starts, duration)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"moon_overlay{i + 1}.png"
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        clip = FVF / f"clip{scene['clip']}.mp4"
        out_clip = OUT / f"moon_scene{i + 1}.mp4"
        sp.render_scene(clip, overlay, ends[i] - starts[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "moon_fv.mp4"
    sp.mux_final(scene_videos, audio, final, list_path=OUT / "moon_list.txt")
    print("VIDEO", final)


if __name__ == "__main__":
    build()






