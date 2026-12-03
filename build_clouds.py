"""Build the third Short: why clouds turn dark before rain.

Reuses the Kokoro af_heart narration path, the FreeVideo background clips and
the two-line keyword caption layout from build_fv.py.

Sources opened and read on 2026-11-25:
  NOAA JetStream  https://www.noaa.gov/jetstream/clouds/color-of-clouds
                  (direct URL returned 403; body read through a reader proxy,
                  recorded in out_en/clouds_script.md)
  Met Office      https://weather.metoffice.gov.uk/learn-about/weather/types-of-weather/clouds/mid-level-clouds
Script: out_en/clouds_script.md
"""
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
FVF = ROOT / "assets" / "ocean2500" / "fv"
SPEED = 0.88

SCENES = [
    {"narr":"Clouds look white on sunny days. The same kind turns dark before rain.","big":"White clouds","sub":"Dark before rain","src":"NOAA","clip":1,"captions":["White clouds","Dark before rain"]},
    {"narr":"NOAA says cloud droplets about the size of light waves scatter all colors equally.","big":"All colors","sub":"Droplets about light-wave size","src":"NOAA","clip":1,"captions":["Droplets about light-wave size","All colors — NOAA"]},
    {"narr":"NOAA says thick clouds block the sunlight, so they look gray from below.","big":"Gray below","sub":"Thick cloud blocks sunlight","src":"NOAA","clip":2,"captions":["Thick = blocked light","Gray below — NOAA"]},
    {"narr":"The Met Office says nimbostratus — dark layers blocking the Sun — brings rain.","big":"Nimbostratus","sub":"Dark layers, steady rain","src":"Met Office","clip":3,"captions":["Nimbostratus = rain cloud","Dark layers — Met Office"]},
    {"narr":"We can say light makes the color. We cannot say yet how much contrast matters. We did not check the original paper. Same cloud, different light.","big":"What we cannot say","sub":"How much contrast?","src":"NOAA / Met Office","clip":1,"captions":["Can say / cannot say yet","Original paper: not checked"]},
]


def build():
    audio, starts, duration = sp.make_audio(SCENES, "clouds", speed=SPEED)
    sp.make_srt(SCENES, starts, duration, OUT / "clouds.srt")
    ends = list(starts[1:]) + [duration]
    sp.check_scene_lengths(starts, duration)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"clouds_overlay{i + 1}.png"
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        clip = FVF / f"clip{scene['clip']}.mp4"
        out_clip = OUT / f"clouds_scene{i + 1}.mp4"
        sp.render_scene(clip, overlay, ends[i] - starts[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "clouds_fv.mp4"
    sp.mux_final(scene_videos, audio, final, list_path=OUT / "clouds_list.txt")
    print("VIDEO", final)


if __name__ == "__main__":
    build()
