"""Build the second Short: why sunsets turn red instead of blue.

Reuses the Kokoro af_heart narration path, the FreeVideo background clips and
the two-line keyword caption layout from build_fv.py.

Sources opened and read on 2026-11-25:
  NASA Space Place  https://spaceplace.nasa.gov/blue-sky/en/
  NOAA GML          https://gml.noaa.gov/grad/about/redsky/
Script: out_en/sunset_script.md
"""
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
FVF = ROOT / "assets" / "ocean2500" / "fv"
SPEED = 0.88

SCENES = [
    {
        "narr": "The same white sunlight gives a blue daytime sky and a red sunset.",
        "big": "White sunlight",
        "sub": "Blue noon, red sunset",
        "src": "NASA / NOAA",
        "clip": 1,
        "captions": ["White sunlight", "Blue daytime / red sunset"],
    },
    {
        "narr": "NASA says the path through air gets much longer near the horizon.",
        "big": "Longer path",
        "sub": "Near the horizon",
        "src": "NASA",
        "clip": 1,
        "captions": ["Longer path", "Near the horizon"],
    },
    {
        "narr": "NASA says air molecules — tiny bits of air — scatter short blue waves most.",
        "big": "Blue scattered",
        "sub": "Air molecules, tiny air bits",
        "src": "NASA",
        "clip": 3,
        "captions": ["Molecules = tiny air bits", "Blue scattered — NASA"],
    },
    {
        "narr": "NOAA says a long path scatters blue away, leaving more red and yellow.",
        "big": "Red + yellow",
        "sub": "A long path leaves them",
        "src": "NOAA",
        "clip": 4,
        "captions": ["Blue away", "Red + yellow through — NOAA"],
    },
    {
        "narr": "We can say air changes the light. We cannot say yet how much dust matters. We did not check the original paper. Same sun, two colors.",
        "big": "What we cannot say",
        "sub": "Dust: how much?",
        "src": "NASA / NOAA",
        "clip": 1,
        "captions": ["Can say / cannot say yet", "Original paper: not checked"],
    },
]


def build():
    audio, starts, duration = sp.make_audio(SCENES, "sunset", speed=SPEED)
    sp.make_srt(SCENES, starts, duration, OUT / "sunset.srt")
    ends = list(starts[1:]) + [duration]
    sp.check_scene_lengths(starts, duration)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"sunset_overlay{i + 1}.png"
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        clip = FVF / f"clip{scene['clip']}.mp4"
        out_clip = OUT / f"sunset_scene{i + 1}.mp4"
        sp.render_scene(clip, overlay, ends[i] - starts[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "sunset_fv.mp4"
    sp.mux_final(scene_videos, audio, final, list_path=OUT / "sunset_list.txt")
    print("VIDEO", final)


if __name__ == "__main__":
    build()
