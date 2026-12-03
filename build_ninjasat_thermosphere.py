r"""Build the Short: a 500 km X-ray CubeSat that sensed the thermosphere.

Narration: local Kokoro-82M af_heart. Background: six perceptually different
AI-generated images made through one serialized FreeVideo job per scene
(FreeVideo / MiniMax H3). On failure, an unused pre-vetted AI frame from the
fallback pool is used and recorded; no same-clip frames, vector art, photos or
real footage. Heading cards, source labels and two-line keyword captions are
overlays. Music: 魔王魂 "Piano 12" at 0.06, not synthetic.

Sources opened on 2026-12-02:
  Ibaraki University (English) https://en.www.ibaraki.ac.jp/news/n/2026/12/02015102.html
  Earth, Planets and Space DOI 10.1186/s40623-026-02557-x
  Scientific Reports DOI 10.1038/s41598-026-72547-2
Script: out_en/ninjasat_thermosphere_script.md

Commands (PowerShell, from the repo root):
  $env:PYTHONPATH = 'E:\yt-shorts-kit'
  & 'C:\Users\neoen\AppData\Local\Programs\Python\Python312\python.exe' build_ninjasat_thermosphere.py --prepare-fallback
  & 'C:\Users\neoen\AppData\Local\Programs\Python\Python312\python.exe' build_ninjasat_thermosphere.py --generate-bg
  & 'C:\Users\neoen\AppData\Local\Programs\Python\Python312\python.exe' build_ninjasat_thermosphere.py --audio-check
  & 'C:\Users\neoen\AppData\Local\Programs\Python\Python312\python.exe' build_ninjasat_thermosphere.py
"""
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import shorts_pipeline as sp
FFMPEG = sp.ffmpeg()

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_ninjasat_thermosphere"
FALLBACK = AI_BG / "fallback_pool"
W, H, FPS = 1080, 1920, 24

SPEED = 1.00

AI_PROMPTS = [
    "vertical 9:16 cinematic view of a small dark X-ray astronomy satellite in low Earth orbit, "
    "Earth's blue limb below, deep star field, cold sunlight on metal panels, slow drift, "
    "no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 abstract visual of faint radio navigation signal arcs around a small satellite, "
    "glowing dots and thin orbital paths over dark blue space, calm scientific mood, "
    "no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 cinematic six-unit cube satellite about five hundred kilometers above Earth, "
    "sun-synchronous polar orbit, thin orange atmospheric glow at the horizon, tiny scale, "
    "no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 scene of two distant satellites at different heights above a blue atmosphere, "
    "one near the poles and one at lower latitude, subtle layered airglow, wide quiet composition, "
    "no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 cinematic polar region of Earth at night with aurora curtains and a faint "
    "satellite track crossing the pole, geomagnetic storm glow, dark ocean and ice below, "
    "no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 wide quiet view of Earth's curved horizon from low orbit with a barely visible "
    "small satellite, soft uncertainty and haze, calm ending, "
    "no people, no text, no letters, no watermark, no logos",
]
AI_SEEDS = [2026120201, 2026120202, 2026120203, 2026120204, 2026120205, 2026120206]

SCENES = [
    dict(narr="Built to see X-rays, not air, it still sensed the atmosphere, lagging the Sun by one to three days.",
         big="Not built for air", sub="1-3 day lag — Ibaraki University",
         src="Source: Ibaraki University, 2026-12-02",
         captions=["Not built for air", "1-3 day lag — Ibaraki University"], kind="hook"),
    dict(narr="Position data did it. A navigation receiver tracked the orbit, Ibaraki University says.",
         big="Position data", sub="navigation receiver — Ibaraki University",
         src="Source: Ibaraki University, 2026-12-02",
         captions=["Position data", "navigation receiver — Ibaraki University"], kind="receiver"),
    dict(narr="Ninja Sat is a six-unit CubeSat about five hundred kilometers up. Data from April to November twenty twenty-four.",
         big="6U CubeSat; April–November 2024", sub="about 500 km — Ibaraki University",
         src="Source: Ibaraki University / Earth, Planets and Space",
         captions=["6U CubeSat; April–November 2024", "about 500 km — Ibaraki University"], kind="cube"),
    dict(narr="In Earth, Planets and Space, the decay correlated with two missions' density readings.",
         big="Spearman 0.85-0.92", sub="Swarm / GRACE-FO — Earth, Planets and Space",
         src="Source: Earth, Planets and Space (2026-10-19)",
         captions=["Spearman 0.85-0.92", "Swarm / GRACE-FO — Earth, Planets and Space"], kind="density"),
    dict(narr="The polar-cap index led or coincided with the response by up to three hours, Scientific Reports says.",
         big="Polar-cap index", sub="up to 3 h ahead — Scientific Reports",
         src="Source: Scientific Reports (2026-10-02)",
         captions=["Polar-cap index", "up to 3 h ahead — Scientific Reports"], kind="polar"),
    dict(narr="We can say the signal is there. We cannot say yet how long the lag really is.",
         big="Can say: signal found", sub="Cannot say: exact lag",
         src="Sources: Ibaraki University / both journals",
         captions=["Can say: signal found", "Cannot say: exact lag"], kind="split"),
]


def prepare_fallback():
    """Six already checked AI frames from earlier builds, used only if generation fails."""
    sources = [
        ROOT / "assets" / "ai_dark_sky" / "bg1.png",
        ROOT / "assets" / "ai_star_twinkle" / "bg1.png",
        ROOT / "assets" / "ai_fog_cloud" / "bg1.png",
        ROOT / "assets" / "ai_cloud_float" / "bg1.png",
        ROOT / "assets" / "ai_dew_point" / "bg1.png",
        ROOT / "assets" / "ai_hot_road_mirage" / "bg1.png",
    ]
    FALLBACK.mkdir(parents=True, exist_ok=True)
    for i, src in enumerate(sources, 1):
        if not src.is_file():
            raise FileNotFoundError(str(src))
        shutil.copyfile(src, FALLBACK / ("%02d.png" % i))
    from check_backgrounds import assert_distinct_backgrounds
    assert_distinct_backgrounds([FALLBACK / ("%02d.png" % i) for i in range(1, 7)])
    print("FALLBACK_READY", FALLBACK)


def generate_background():
    from background_generator import generate_backgrounds
    entries = generate_backgrounds(AI_PROMPTS, AI_SEEDS, AI_BG, FFMPEG,
                                   fallback_pool=FALLBACK, frame_seconds=1.0)
    print("BACKGROUND_ENTRIES", len(entries))
    for e in entries:
        print("BG", e["index"], e.get("source"), e.get("error"))


def draw_scene_image(scene, bg_path, path):
    img = Image.open(bg_path).convert("RGBA")
    if img.size != (W, H):
        img = img.resize((W, H), Image.LANCZOS)
    shade = Image.new("RGBA", (W, H), (4, 16, 38, 58))
    img = Image.alpha_composite(img, shade)
    d = ImageDraw.Draw(img, "RGBA")
    sp.draw_chrome(d, scene["big"], scene["sub"], scene["src"],
                   scene["captions"])
    img.save(path)


def build():
    for i in range(1, len(SCENES) + 1):
        p = AI_BG / ("bg%d.png" % i)
        if not p.is_file():
            raise FileNotFoundError(
                str(p) + " — run --generate-bg first; no vector or photo substitute is allowed.")
    from check_backgrounds import assert_distinct_backgrounds
    assert_distinct_backgrounds([AI_BG / ("bg%d.png" % i) for i in range(1, len(SCENES) + 1)])
    audio, starts, duration = sp.make_audio(
        SCENES, "ninjasat_thermosphere", speed=SPEED)
    sp.make_srt(SCENES, starts, duration, OUT / "ninjasat_thermosphere.srt")
    lengths = sp.check_scene_lengths(starts, duration)
    entries = []
    for i, scene in enumerate(SCENES):
        img = OUT / ("ninjasat_thermosphere_overlay%d.png" % (i + 1))
        draw_scene_image(scene, AI_BG / ("bg%d.png" % (i + 1)), img)
        entries.append((img, lengths[i]))
    sp.write_concat_list(entries, OUT / "ninjasat_thermosphere_list.txt")
    final = OUT / "ninjasat_thermosphere.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "ninjasat_thermosphere_list.txt"),
        "-i", str(audio), "-i", str(sp.BGM),
        "-vf", "scale=%d:%d,fps=%d" % (sp.W, sp.H, sp.FPS),
        "-filter_complex", sp.audio_mix_filter(),
        "-map", "0:v:0", "-map", "[mix]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(sp.FPS),
        "-c:a", "aac", "-b:a", "192k", "-shortest", str(final),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    print("VIDEO", final)
    sp.report_audio(SCENES, starts, duration, lengths)
    sp.check_duration(duration)


if __name__ == "__main__":
    if "--prepare-fallback" in sys.argv:
        prepare_fallback()
    elif "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = sp.make_audio(
            SCENES, "ninjasat_thermosphere", speed=SPEED)
        sp.report_audio(SCENES, starts, duration,
                        sp.scene_lengths(starts, duration))
        sp.check_duration(duration)
    else:
        build()
