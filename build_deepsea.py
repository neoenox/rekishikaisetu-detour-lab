"""Build the fourth Short: what happens at the deepest, darkest ocean.

Reuses the Kokoro af_heart narration path, the FreeVideo background clips and
the two-line keyword caption layout from build_fv.py.

Sources opened and read on 2026-11-25:
  NOAA Ocean Exploration  https://oceanexplorer.noaa.gov/ocean-fact/light-distributed/
  NOAA National Ocean Service  https://oceanservice.noaa.gov/ocean/five-ocean-terms.html
Script: out_en/deep_sea_script.md
"""
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
FVF = ROOT / "assets" / "ocean2500" / "deep"
SPEED = 0.88

SCENES = [
    {"narr":"You may have heard the ocean is blue because water absorbs red light.","big":"Common story","sub":"Water absorbs red light","src":"NOAA","clip":1,"captions":["Common story: blue ocean","Water absorbs red light"]},
    {"narr":"Below that blue, NOAA says, sunlight stops at 1,000 meters.","big":"Sunlight stops","sub":"At 1,000 meters","src":"NOAA","clip":2,"captions":["Sunlight stops: 1,000 m","NOAA — no light below"]},
    {"narr":"NOAA calls it the aphotic zone — no sunlight — and says animals make the only light.","big":"Aphotic zone","sub":"No sunlight; animals make light","src":"NOAA","clip":3,"captions":["Aphotic = no sunlight","Animals make light — NOAA"]},
    {"narr":"The hadal zone — named for Hades, the Greek underworld — starts near 6,000 meters, NOAA says.","big":"Hadal zone","sub":"Named for Hades, near 6,000 m","src":"NOAA","clip":3,"captions":["Hadal zone: near 6,000 m","Named for Hades"]},
    {"narr":"We can say light ends, life adapts. We cannot say yet how many species live there. We did not check the original paper. Same blue ocean.","big":"What we cannot say","sub":"How many species?","src":"NOAA","clip":2,"captions":["Can say / cannot say yet","Original paper: not checked"]},
]


def build():
    audio, starts, duration = sp.make_audio(SCENES, "deepsea", speed=SPEED)
    sp.make_srt(SCENES, starts, duration, OUT / "deepsea.srt")
    ends = list(starts[1:]) + [duration]
    sp.check_scene_lengths(starts, duration)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"deepsea_overlay{i + 1}.png"
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        clip = FVF / f"clip{scene['clip']}.mp4"
        out_clip = OUT / f"deepsea_scene{i + 1}.mp4"
        sp.render_scene(clip, overlay, ends[i] - starts[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "deepsea_fv.mp4"
    sp.mux_final(scene_videos, audio, final, list_path=OUT / "deepsea_list.txt")
    print("VIDEO", final)


if __name__ == "__main__":
    build()

