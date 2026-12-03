"""Build the Short: seawater can stay liquid below 0 °C because salt lowers its freezing point.

Narration: local Kokoro-82M ``af_heart``. Background: seven frames from one
AI-generated FreeVideo / MiniMax H3 polar-water clip in ``assets/ai_polar_water/``,
or, if the single allowed generation fails, seven frames from the already
checked AI-generated ice-in-water clip in ``assets/ai_ice_floats/``. Heading
cards, arrows, labels, the can-say split and two-line keyword captions are
overlays on those AI frames; no vector artwork, hand-drawn scenery, photo,
stock image or real footage is the background. Music: 魔王魂 "Piano 12" at
0.06 volume, not synthetic.

Sources opened directly with ``read`` on 2026-11-30:
  NOAA Jetstream, "Sea Water"
      https://www.noaa.gov/jetstream/ocean/sea-water
  NOAA National Ocean Service, "Can the ocean freeze?"
      https://oceanservice.noaa.gov/facts/oceanfreeze.html
  National Snow and Ice Data Center (University of Colorado Boulder),
  "Science of Sea Ice"
      https://nsidc.org/learn/parts-cryosphere/sea-ice/science-sea-ice

Script: out_en/polar_water_script.md
Target slot: 2027-01-25 21:30 JST. This build does not upload or schedule.

Commands (in this order), with PYTHONPATH set to E:/yt-shorts-kit:
  python build_polar_water.py --generate-bg
  python build_polar_water.py --audio-check
  python build_polar_water.py
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import shorts_pipeline as sp
from detour_ffmpeg import ffmpeg as _ffmpeg
FFMPEG = _ffmpeg()

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_polar_water"
FV_OUTPUT = Path(r"E:\FreeVideo\runtime\ComfyUI\output")
# Previously checked AI-generated ice-in-water clip; used only on failure.
FALLBACK_CLIP = ROOT / "assets" / "ai_ice_floats" / "ice_floats_clip.mp4"
W, H, FPS = sp.W, sp.H, sp.FPS
FRAME_TIMES = [0.2, 0.7, 1.2, 1.7, 2.2, 2.7, 3.2]
# One low-memory one-pass profile only: 320x576, 4 s, 4 steps.
AI_SEED = 20270125
AI_PROMPT = (
    "vertical 9:16 cinematic close-up of dark polar seawater at the edge of "
    "thin floating sea ice, cold deep blue water, soft overcast polar light, "
    "gentle ripples and small Ice fragments, calm still camera, no people, "
    "no animals, no text, no letters, no watermark, no logos, no buildings"
)

SCENES = [
    {"narr": "Sea water stays liquid below zero. NOAA says salt lowers freezing to about minus two Celsius.",
     "big": "Liquid below 0°C", "sub": "Salt lowers freezing — NOAA",
     "src": "Source: NOAA Jetstream", "kind": "hook",
     "captions": ["Sea water: liquid below 0°C", "Freezing: about -2°C (NOAA)"]},
    {"narr": "Fresh water freezes at zero. NOAA gives minus two for thirty-five parts per thousand.",
     "big": "0°C vs about -2°C", "sub": "Fresh / sea water (35 ppt)",
     "src": "Source: NOAA Jetstream", "kind": "scale",
     "captions": ["Fresh water: 0°C", "35 ppt sea water: -2°C"]},
    {"narr": "National Snow and Ice Data Center says polar sea water freezes at minus one point eight Celsius.",
     "big": "Polar: -1.8°C", "sub": "About 32 PSU — NSIDC",
     "src": "Source: National Snow and Ice Data Center", "kind": "polar",
     "captions": ["Polar sea water: -1.8°C", "NSIDC — about 32 PSU"]},
    {"narr": "NOAA says sea ice contains very little salt; only the water freezes.",
     "big": "Ice keeps little salt", "sub": "Only the water freezes",
     "src": "Source: NOAA Ocean Service", "kind": "ice",
     "captions": ["Sea ice: very little salt", "Only water freezes"]},
    {"narr": "We can say salt lowers freezing. One number for all polar water is not in sources.",
     "big": "What we can say", "sub": "What is not in sources",
     "src": "Original paper: not checked", "kind": "split",
     "captions": ["Salt lowers freezing", "One number for all: not in sources"]},
    {"narr": "Below zero, sea water can stay liquid. We did not check the original paper.",
     "big": "Sea water below 0°C", "sub": "Still liquid",
     "src": "Source: NOAA / NSIDC", "kind": "final",
     "captions": ["Below 0°C: still liquid", "Original paper: not checked"]},
]
FINAL_CARD = dict(SCENES[-1], sub="Original paper: not checked",
                  src="Sources: NOAA / NSIDC")


fit_text = sp.fit_text
arrow = sp.arrow


def ai_background(idx):
    path = AI_BG / f"bg{idx}.png"
    if not path.exists():
        raise FileNotFoundError(
            f"missing AI background frame: {path}. Run --generate-bg first; "
            "no vector or photo substitute is allowed."
        )
    img = Image.open(path).convert("RGBA").resize((W, H), Image.LANCZOS)
    shade = Image.new("RGBA", (W, H), (4, 16, 38, 66))
    return Image.alpha_composite(img, shade)


def draw_hook(d):
    """The freezing point moves from 0 °C down to about -2 °C."""
    d.rounded_rectangle([90, 730, 480, 860], radius=24, fill=(10, 50, 88, 230))
    fit_text(d, "fresh: 0°C", 110, 760, 46, "Bold", (255, 245, 205, 255), 350, center=True)
    d.rounded_rectangle([600, 730, 990, 860], radius=24, fill=(8, 36, 76, 230))
    fit_text(d, "sea: about -2°C", 620, 760, 44, "Bold", (215, 240, 255, 255), 350, center=True)
    arrow(d, (490, 700), (600, 790), (255, 220, 140, 235), 11, 24)
    fit_text(d, "salt", 490, 640, 38, "Medium", (255, 235, 190, 250), 180, center=True)


def draw_scale(d):
    d.rounded_rectangle([100, 760, 500, 1120], radius=28, fill=(12, 56, 94, 225))
    d.rounded_rectangle([580, 760, 980, 1120], radius=28, fill=(6, 36, 78, 230))
    fit_text(d, "fresh water", 120, 800, 42, "Bold", (255, 245, 205, 255), 360, center=True)
    fit_text(d, "0°C", 120, 920, 76, "Bold", (255, 255, 255, 255), 360, center=True)
    fit_text(d, "sea water", 600, 800, 42, "Bold", (215, 240, 255, 255), 360, center=True)
    fit_text(d, "-2°C", 600, 920, 76, "Bold", (255, 255, 255, 255), 360, center=True)
    fit_text(d, "35 ppt", 600, 1050, 38, "Regular", (205, 230, 255, 250), 360, center=True)
    arrow(d, (510, 950), (570, 950), (255, 215, 145, 235), 10, 20)


def draw_polar(d):
    d.rounded_rectangle([100, 760, 980, 1160], radius=28, fill=(8, 46, 86, 225))
    fit_text(d, "polar sea water", 140, 800, 48, "Bold", (225, 245, 255, 255), 800, center=True)
    fit_text(d, "-1.8°C", 140, 900, 92, "Bold", (255, 255, 255, 255), 800, center=True)
    fit_text(d, "freezing begins — NSIDC", 140, 1060, 38, "Medium", (255, 235, 200, 250), 800, center=True)
    d.ellipse([150, 610, 186, 646], outline=(220, 245, 255, 235), width=6)
    fit_text(d, "ice edge", 205, 606, 36, "Regular", (215, 240, 255, 245), 300)


def draw_ice(d):
    d.rounded_rectangle([100, 780, 500, 1160], radius=28, fill=(12, 54, 92, 225))
    d.rounded_rectangle([600, 780, 980, 1160], radius=28, fill=(6, 34, 72, 230))
    fit_text(d, "sea ice", 120, 820, 44, "Bold", (255, 245, 205, 255), 360, center=True)
    fit_text(d, "little salt", 120, 960, 46, "Medium", (255, 255, 255, 250), 360, center=True)
    fit_text(d, "water", 620, 820, 44, "Bold", (215, 240, 255, 255), 340, center=True)
    fit_text(d, "salt stays", 620, 960, 44, "Medium", (255, 255, 255, 250), 340, center=True)
    arrow(d, (510, 980), (585, 980), (255, 215, 145, 235), 10, 20)


def draw_split(d):
    d.rounded_rectangle([90, 760, 500, 1200], radius=28, fill=(10, 60, 90, 225))
    d.rounded_rectangle([580, 760, 990, 1200], radius=28, fill=(55, 30, 55, 225))
    fit_text(d, "We can say", 120, 820, 46, "Bold", (220, 245, 255, 255), 350)
    fit_text(d, "salt lowers", 120, 920, 38, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "freezing", 120, 1000, 38, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "Not in sources", 610, 820, 44, "Bold", (255, 225, 210, 255), 350)
    fit_text(d, "one number", 610, 920, 36, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "for all polar water", 610, 1000, 34, "Medium", (255, 255, 255, 245), 350)


def draw_final(d):
    fit_text(d, "0°C", 165, 700, 60, "Bold", (255, 245, 205, 255), 240, center=True)
    arrow(d, (370, 750), (610, 750), (255, 220, 140, 235), 12, 26)
    fit_text(d, "-2°C", 700, 700, 60, "Bold", (215, 240, 255, 255), 240, center=True)
    fit_text(d, "still liquid", 440, 880, 42, "Medium", (255, 255, 255, 250), 300, center=True)


DRAW = {"hook": draw_hook, "scale": draw_scale, "polar": draw_polar,
        "ice": draw_ice, "split": draw_split, "final": draw_final}


def draw_scene_image(scene, path):
    idx = {"hook": 1, "scale": 2, "polar": 3, "ice": 4,
           "split": 5, "final": 6, "finalcard": 7}
    kind = scene["kind"]
    img = ai_background(7 if kind == "finalcard" else idx[kind])
    d = ImageDraw.Draw(img, "RGBA")
    DRAW["final" if kind == "finalcard" else kind](d)
    sp.draw_chrome(d, scene["big"], scene["sub"], scene["src"],
                   scene["captions"])
    img.save(path)


def extract_frames(dest):
    AI_BG.mkdir(parents=True, exist_ok=True)
    for idx, t in enumerate(FRAME_TIMES, 1):
        target = AI_BG / f"bg{idx}.png"
        cmd = [FFMPEG, "-y", "-ss", f"{t:.2f}", "-i", str(dest),
               "-frames:v", "1", "-vf", f"scale={W}:{H}", str(target)]
        subprocess.run(cmd, check=True, capture_output=True)
    print("AI_CLIP", dest)
    print("AI_FRAMES", [str(AI_BG / f"bg{i}.png") for i in range(1, 8)])


def reuse_checked_clip(reason):
    """Only a checked, topic-appropriate AI clip may substitute on failure."""
    if not FALLBACK_CLIP.exists():
        raise FileNotFoundError(f"no checked fallback clip: {FALLBACK_CLIP}")
    dest = AI_BG / "polar_water_reused_clip.mp4"
    shutil.copyfile(FALLBACK_CLIP, dest)
    extract_frames(dest)
    print("BACKGROUND_REUSED", dest, "reason:", reason)


def generate_background():
    """Queue exactly one low-memory job; reuse a checked AI clip on failure."""
    os.environ.setdefault("FREEVIDEO_URL", "http://127.0.0.1:8189")
    sp.ensure_ytkit()
    from ytkit import freevideo
    AI_BG.mkdir(parents=True, exist_ok=True)
    for old in [AI_BG / "polar_water_clip.mp4", AI_BG / "generation_record.json"]:
        if old.exists():
            old.unlink()
    for i in range(1, 8):
        old = AI_BG / f"bg{i}.png"
        if old.exists():
            old.unlink()
    record = {"date": "2026-11-30", "prompt": AI_PROMPT, "seed": AI_SEED,
              "profile": "320x576, 4.0 s, one pass, quality=fastest, base_steps=4",
              "queue_before": None, "prompt_id": None, "status": None,
              "clip": None, "fallback": None, "error": None}
    try:
        running, pending = freevideo.queue_state()
        record["queue_before"] = [running, pending]
        print("QUEUE_BEFORE", running, pending)
        if running or pending:
            raise RuntimeError(
                f"FreeVideo queue busy ({running} running, {pending} pending); no job submitted"
            )
        graph = freevideo.graph(AI_PROMPT, 320, 576, 4.0, seed=AI_SEED,
                                quality="fastest", base_steps=4)
        response = freevideo.post("/prompt", {"prompt": graph}, timeout=90)
        pid = response.get("prompt_id")
        record["prompt_id"] = pid
        if not pid:
            raise RuntimeError(f"FreeVideo did not return a prompt id: {response}")
        print("PROMPT_ID", pid)
        entry, status = freevideo.wait(pid, limit=900, poll=15)
        record["status"] = status
        if entry is None:
            raise RuntimeError(f"FreeVideo generation failed: {status}")
        clip = freevideo.video_of(entry, output_root=FV_OUTPUT)
        if clip is None or not Path(clip).exists():
            raise RuntimeError(
                f"FreeVideo produced no mp4: status={status}, outputs={entry.get('outputs')}"
            )
        dest = AI_BG / "polar_water_clip.mp4"
        shutil.copyfile(clip, dest)
        extract_frames(dest)
        record["clip"] = str(dest)
        print("BACKGROUND_NEW", dest, "from", clip)
    except Exception as exc:
        record["error"] = str(exc)
        print("GENERATION_FAILED", str(exc))
        reuse_checked_clip(str(exc))
        record["fallback"] = str(FALLBACK_CLIP)
    (AI_BG / "generation_record.json").write_text(
        json.dumps(record, indent=2), encoding="utf8"
    )
    print("GENERATION_RECORD", record)


def build(force_audio=False):
    audio, starts, duration = sp.make_audio(
        SCENES, "polar_water", out_dir=OUT, force=force_audio, speed=0.98)
    sp.make_srt(SCENES, starts, duration, OUT / "polar_water.srt")
    ends = list(starts[1:]) + [duration]
    scene_lengths = sp.check_scene_lengths(starts, duration)
    sp.check_duration(duration)
    final_at = starts[5] + 1.8
    assert starts[5] < final_at < duration
    final_card = OUT / "polar_water_overlay7.png"
    draw_scene_image(dict(FINAL_CARD, kind="finalcard"), final_card)
    entries = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"polar_water_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        if i + 1 < len(SCENES):
            entries.append((img, ends[i] - starts[i]))
        else:
            entries += [(img, final_at - starts[i]),
                        (final_card, ends[i] - final_at),
                        (final_card, None)]
    sp.write_concat_list(entries, OUT / "polar_water_list.txt")

    final = OUT / "polar_water_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "polar_water_list.txt"),
        "-i", str(audio), "-i", str(sp.BGM),
        "-vf", f"scale={W}:{H},fps={FPS}",
        "-filter_complex", sp.audio_mix_filter(),
        "-map", "0:v:0", "-map", "[mix]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k", "-shortest", str(final),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    words = sum(len(s["narr"].split()) for s in SCENES)
    print("VIDEO", final)
    print("WORDS", words)
    print("SCENE_STARTS", starts)
    print("SCENE_LENGTHS", scene_lengths)
    print("DURATION", duration)
    print("FINAL_CARD_AT", final_at)


if __name__ == "__main__":
    if "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = sp.make_audio(
            SCENES, "polar_water", out_dir=OUT, force="--force-audio" in sys.argv,
            speed=0.98)
        ends = list(starts[1:]) + [duration]
        print("WORDS", sum(len(s["narr"].split()) for s in SCENES))
        print("SCENE_LENGTHS", [round(ends[i] - starts[i], 3) for i in range(len(ends) - 1)])
        print("DURATION", duration)
    else:
        build(force_audio="--force-audio" in sys.argv)
