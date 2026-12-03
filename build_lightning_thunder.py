"""Build the Short: the flash and thunder start together, but light reaches you first.

Narration: local Kokoro-82M `af_heart`. Background: six frames extracted from
the AI-generated lightning clip in assets/ai_lightning_thunder/lightning_source.mp4
(FreeVideo / MiniMax H3, prompt and job ID in VIDEO_LIGHTNING_THUNDER.md) into
assets/ai_lightning_thunder/bg1-6.png. Heading cards, arrows, labels and
two-line keyword captions are overlays on those AI frames. Music: 魔王魂 "Piano 12" at low volume.


Sources opened directly on 2026-11-29:
  NASA Glenn Research Center, "Lightning Strike"
      https://www.grc.nasa.gov/WWW/k-12/airplane/sound2.html
  NOAA / NWS JetStream, "The Sound of Thunder"
      https://www.noaa.gov/jetstream/lightning/sound-of-thunder
  NOAA / NWS JetStream, "Learning Lesson: Determining distance to a Thunderstorm"
      https://www.noaa.gov/jetstream/lightning/sound-of-thunder/learning-lesson-determining-distance-to-thunderstorm
Script: out_en/lightning_thunder_script.md
"""
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

import shorts_pipeline as sp
FFMPEG = sp.ffmpeg()

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_lightning_thunder"
W, H, FPS = 1080, 1920, 24

SPEED = 0.9

SCENES = [
    {"narr": "Lightning heats air to 30,000 degrees Celsius, yet its flash reaches you before its thunder.",
     "big": "30,000°C air", "sub": "Flash before thunder", "src": "Source: NOAA / NASA",
     "kind": "heat", "captions": ["30,000°C air", "Flash before thunder"]},
    {"narr": "NASA says we see the flash immediately. Sound travels much slower.",
     "big": "Light: near-instant", "sub": "Sound: slower", "src": "Source: NASA Glenn",
     "kind": "light", "captions": ["Light: near-instant", "Sound: slower"]},
    {"narr": "NOAA says thunder is the shock wave from that sudden heat. One strike, two signals.",
     "big": "Thunder = shock wave", "sub": "One strike, two signals", "src": "Source: NOAA JetStream",
     "kind": "shock", "captions": ["Thunder = shock wave", "NOAA JetStream"]},
    {"narr": "Count the gap: NOAA says sound goes about one mile every five seconds.",
     "big": "5 s per mile", "sub": "An approximation", "src": "Source: NOAA lesson",
     "kind": "count", "captions": ["5 s per mile", "NOAA lesson"]},
    {"narr": "So the flash wins. We can say light is fast and sound is slow.",
     "big": "Flash wins", "sub": "What we can say", "src": "Source: NASA / NOAA",
     "kind": "say", "captions": ["Flash wins", "What we can say"]},
    {"narr": "What is not in our sources: the exact speed of sound on your day. We did not check the original paper.",
     "big": "What we cannot say", "sub": "Original paper: not checked", "src": "Source: NASA / NOAA",
     "kind": "gap", "captions": ["Exact sound speed: not checked", "Original paper: not checked"]},
    {"narr": "Flash first, thunder later.",
     "big": "Flash first", "sub": "Light beats sound", "src": "NASA / NOAA",
     "kind": "final", "captions": ["Flash first", "Thunder later"]},
]


def ai_background(idx):
    path = AI_BG / f"bg{idx}.png"
    if not path.exists():
        raise FileNotFoundError(f"missing AI background frame: {path}")
    img = Image.open(path).convert("RGBA").resize((W, H), Image.LANCZOS)
    shade = Image.new("RGBA", (W, H), (3, 18, 44, 62))
    return Image.alpha_composite(img, shade)


def draw_heat(d):
    sp.arrow(d, (540, 1240), (540, 700), (255, 225, 150, 240), 14, 28)
    d.rounded_rectangle([290, 780, 790, 920], radius=24, fill=(2, 18, 45, 225))
    sp.fit_text(d, "30,000°C", 330, 810, 62, "Bold", (255, 240, 180, 255), 420, center=True)
    sp.fit_text(d, "air heated in a fraction of a second", 120, 1320, 34,
             "Regular", (215, 238, 255, 245), 840, center=True)


def draw_light(d):
    sp.arrow(d, (330, 1250), (330, 600), (255, 230, 150, 250), 16, 32)
    sp.arrow(d, (760, 1250), (760, 1010), (255, 170, 150, 225), 10, 22)
    sp.fit_text(d, "LIGHT", 435, 620, 44, "Bold", (255, 240, 180, 255), 210, center=True)
    sp.fit_text(d, "SOUND", 440, 1070, 40, "Bold", (255, 195, 175, 255), 200, center=True)


def draw_shock(d):
    sp.arrow(d, (540, 1250), (540, 640), (255, 225, 150, 240), 12, 26)
    sp.arrow(d, (540, 900), (830, 900), (160, 220, 255, 240), 14, 28)
    sp.fit_text(d, "flash", 440, 1120, 38, "Medium", (255, 245, 220, 255), 200, center=True)
    sp.fit_text(d, "shock wave", 390, 810, 38, "Medium", (200, 235, 255, 255), 300, center=True)


def draw_count(d):
    d.line([(160, 1000), (920, 1000)], fill=(255, 255, 255, 180), width=8)
    d.line([(160, 960), (160, 1040)], fill=(255, 230, 150, 250), width=10)
    d.line([(820, 960), (820, 1040)], fill=(255, 170, 150, 250), width=10)
    sp.arrow(d, (200, 900), (780, 900), (205, 235, 255, 235), 10, 22)
    sp.fit_text(d, "flash", 100, 1060, 38, "Medium", (255, 245, 220, 255), 160)
    sp.fit_text(d, "thunder", 730, 1060, 38, "Medium", (255, 205, 190, 255), 220)
    d.rounded_rectangle([390, 760, 690, 880], radius=24, fill=(2, 18, 45, 225))
    sp.fit_text(d, "5 s = 1 mile", 410, 790, 46, "Bold", (255, 240, 180, 255), 260, center=True)


def draw_summary(d):
    d.rounded_rectangle([90, 720, 510, 1130], radius=28, fill=(10, 60, 90, 225))
    d.rounded_rectangle([570, 720, 990, 1130], radius=28, fill=(55, 30, 55, 225))
    sp.fit_text(d, "We can say", 120, 780, 46, "Bold", (220, 245, 255, 255), 360)
    sp.fit_text(d, "Light is fast", 120, 880, 36, "Medium", (255, 255, 255, 245), 360)
    sp.fit_text(d, "Sound is slow", 120, 960, 36, "Medium", (255, 255, 255, 245), 360)
    sp.fit_text(d, "Not in sources", 600, 780, 46, "Bold", (255, 225, 210, 255), 360)
    sp.fit_text(d, "Sound speed today", 600, 880, 36, "Medium", (255, 255, 255, 245), 360)
    sp.fit_text(d, "Original paper", 600, 960, 36, "Medium", (255, 255, 255, 245), 360)


def draw_say(d):
    draw_summary(d)


def draw_gap(d):
    draw_summary(d)


def draw_final(d):
    sp.arrow(d, (540, 1280), (540, 720), (255, 230, 150, 240), 14, 28)
    sp.fit_text(d, "FLASH", 380, 760, 60, "Bold", (255, 240, 180, 255), 320, center=True)


DRAW = {"heat": draw_heat, "light": draw_light, "shock": draw_shock,
        "count": draw_count, "say": draw_say, "gap": draw_gap, "final": draw_final}
BG_INDEX = {"heat": 1, "light": 2, "shock": 3, "count": 4,
            "say": 5, "gap": 6, "final": 6}


def draw_scene_image(scene, path):
    img = ai_background(BG_INDEX[scene["kind"]])
    d = ImageDraw.Draw(img, "RGBA")
    DRAW[scene["kind"]](d)
    sp.draw_chrome(d, scene["big"], scene["sub"], scene["src"],
                   scene["captions"])
    img.save(path)


def build():
    audio, starts, duration = sp.make_audio(
        SCENES, "lightning_thunder", speed=SPEED)
    sp.make_srt(SCENES, starts, duration, OUT / "lightning_thunder.srt")
    ends = list(starts[1:]) + [duration]
    lengths = sp.check_scene_lengths(starts, duration)
    entries = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"lightning_thunder_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        entries.append((img, ends[i] - starts[i]))
    sp.write_concat_list(entries, OUT / "lightning_thunder_list.txt")

    final = OUT / "lightning_thunder_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "lightning_thunder_list.txt"),
        "-i", str(audio), "-i", str(sp.BGM),
        "-vf", f"scale={sp.W}:{sp.H},fps={sp.FPS}",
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
    build()
