"""Build the Short: tiny cloud droplets and air motion keep clouds up.

Narration: local Kokoro-82M ``af_heart``. Background: seven frames from one
already checked AI-generated FreeVideo / MiniMax H3 sky clip with visible clouds in
``assets/ai_cloud_float/``. Heading/source cards, droplet markers, updraft
arrows, the can-say split and two-line keyword captions are overlays on those
AI frames; no vector artwork, hand-drawn scenery, photo, stock image or real
footage is the background. Music: 魔王魂 "Piano 12" at 0.06, not synthetic.

Sources opened directly with ``read`` on 2026-11-30:
  UCAR Center for Science Education, "Your Cloud Questions Answered"
      https://scied.ucar.edu/kids/clouds-raindrops/cloud-questions
  UCAR Center for Science Education, "Clouds and How They Form"
      https://scied.ucar.edu/learning-zone/clouds/how-clouds-form
  NOAA / NESDIS, "What Makes It Rain?" (published 2025-08-27)
      https://www.nesdis.noaa.gov/about/k-12-education/atmosphere/what-makes-it-rain
  NASA Global Precipitation Measurement, "Frequently Asked Questions"
      https://gpm.nasa.gov/education/faq

Script: out_en/cloud_float_script.md
Target slot: 2027-01-20 21:30 JST. This build does not upload or schedule.

Commands (in this order):
  PYTHONPATH=E:\\yt-shorts-kit python build_cloud_float.py --generate-bg
  PYTHONPATH=E:\\yt-shorts-kit python build_cloud_float.py --reuse-bg
  PYTHONPATH=E:\\yt-shorts-kit python build_cloud_float.py --audio-check
  PYTHONPATH=E:\\yt-shorts-kit python build_cloud_float.py
"""
import json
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
AI_BG = ROOT / "assets" / "ai_cloud_float"
CHECKED_CLIP = ROOT / "assets" / "ai_fog_cloud" / "fv_clip.mp4"
FV_OUTPUT = Path(r"E:\FreeVideo\runtime\ComfyUI\output")
W, H, FPS = sp.W, sp.H, sp.FPS
SPEED = 1.06
FRAME_TIMES = [0.2, 0.8, 1.4, 2.0, 2.6, 3.2, 3.8]
CHECKED_CLIP = ROOT / "assets" / "ocean2500" / "sky" / "clip1.mp4"
# One low-memory one-pass FreeVideo profile only: 320x576, 4 s, 4 steps.
AI_SEED = 20270120
AI_PROMPT = (
    "vertical 9:16 cinematic view of a single fluffy white cumulus cloud "
    "floating high in a pale blue sky, soft rounded cloud edges, gentle "
    "sunlight, very slow upward drift of tiny mist droplets, calm still camera, "
    "no people, no animals, no text, no letters, no watermark, no logos, "
    "no rain, no thunder, no forest, no ground"
)

SCENES = [
    {"narr": "A small cumulus cloud weighs five hundred fifty tons, yet stays up. Its droplets are tiny.",
     "big": "550 tons, still up", "sub": "Tiny droplets — UCAR",
     "src": "Source: UCAR Center for Science Education", "kind": "hook",
     "captions": ["550 tons, still up", "Tiny droplets"]},
    {"narr": "University Corporation for Atmospheric Research says droplets float; larger ones fall as rain.",
     "big": "Tiny drops float", "sub": "Larger ones fall — UCAR",
     "src": "Source: UCAR Center for Science Education", "kind": "drops",
     "captions": ["Tiny drops float", "Larger ones fall"]},
    {"narr": "The National Oceanic and Atmospheric Administration says updrafts hold droplets until too heavy.",
     "big": "Updrafts hold drops", "sub": "Too heavy: fall — NOAA",
     "src": "Source: NOAA NESDIS", "kind": "updraft",
     "captions": ["Updrafts hold drops", "Too heavy: fall"]},
    {"narr": "NASA's Global Precipitation Measurement mission says drops and ice outgrow updraft support.",
     "big": "Grow past support", "sub": "Drops and ice — NASA GPM",
     "src": "Source: NASA GPM", "kind": "nasa",
     "captions": ["Grow past support", "Drops and ice"]},
    {"narr": "We can say tiny drops and rising air keep clouds up. No single fall threshold in sources. We did not check the original paper.",
     "big": "What we can say", "sub": "What is not in sources",
     "src": "Original paper: not checked", "kind": "split",
     "captions": ["Tiny drops + rising air", "No fall threshold in sources"]},
    {"narr": "A heavy cloud stays up on tiny droplets.",
     "big": "Heavy cloud stays up", "sub": "Its droplets are tiny",
     "src": "Source: UCAR / NOAA / NASA", "kind": "final",
     "captions": ["Heavy cloud stays up", "Tiny droplets"]},
]
FINAL_CARD = dict(SCENES[-1], sub="Original paper: not checked",
                  src="Source: UCAR / NOAA / NASA")


fit_text = sp.fit_text
arrow = sp.arrow


def ai_background(idx):
    path = AI_BG / f"bg{idx}.png"
    if not path.exists():
        raise FileNotFoundError(
            f"missing AI background frame: {path}. Run --generate-bg or "
            "--reuse-bg first; no vector or photo substitute is allowed."
        )
    img = Image.open(path).convert("RGBA").resize((W, H), Image.LANCZOS)
    shade = Image.new("RGBA", (W, H), (4, 16, 38, 58))
    return Image.alpha_composite(img, shade)


def droplet(d, x, y, r=11, color=(230, 248, 255, 245)):
    """Annotation marker over a droplet in the AI frame, not a background."""
    d.ellipse([x - r, y - r, x + r, y + r], outline=color, width=5)
    d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=color)


def draw_hook(d):
    d.rounded_rectangle([90, 700, 500, 880], radius=26, fill=(6, 32, 64, 230))
    fit_text(d, "550 tons", 110, 740, 52, "Bold", (255, 240, 190, 255), 370, center=True)
    droplet(d, 790, 640, 13)
    fit_text(d, "tiny drops", 640, 555, 38, "Medium", (220, 245, 255, 250), 320, center=True)
    arrow(d, (790, 820), (790, 680), (255, 220, 140, 235), 12, 28)
    fit_text(d, "still up", 670, 860, 36, "Regular", (210, 235, 255, 245), 250, center=True)


def draw_drops(d):
    droplet(d, 200, 690, 12)
    droplet(d, 320, 760, 9)
    droplet(d, 430, 660, 8)
    fit_text(d, "float", 165, 830, 40, "Medium", (215, 245, 255, 250), 300, center=True)
    arrow(d, (640, 900), (790, 620), (150, 215, 255, 235), 11, 26)
    droplet(d, 880, 560, 24)
    fit_text(d, "larger → fall", 700, 450, 38, "Medium", (255, 240, 205, 250), 360, center=True)


def draw_updraft(d):
    for x in (230, 420, 610):
        arrow(d, (x, 1010), (x, 600), (150, 215, 255, 220), 10, 24)
        droplet(d, x, 570, 11)
    fit_text(d, "updraft", 300, 1070, 42, "Bold", (255, 240, 190, 255), 380, center=True)
    d.rounded_rectangle([700, 780, 1000, 920], radius=24, fill=(10, 48, 88, 225))
    fit_text(d, "too heavy", 720, 820, 40, "Bold", (255, 225, 210, 255), 260, center=True)
    arrow(d, (860, 780), (880, 650), (255, 200, 150, 230), 10, 22)


def draw_nasa(d):
    droplet(d, 260, 700, 12)
    droplet(d, 410, 630, 16)
    d.polygon([(570, 590), (600, 630), (570, 670), (540, 630)],
              fill=(210, 240, 255, 235))
    arrow(d, (700, 920), (480, 640), (150, 215, 255, 230), 11, 26)
    droplet(d, 810, 580, 26)
    fit_text(d, "grow", 720, 470, 40, "Medium", (255, 240, 205, 250), 300, center=True)
    fit_text(d, "drops + ice", 200, 900, 38, "Medium", (220, 245, 255, 250), 400, center=True)


def draw_split(d):
    d.rounded_rectangle([90, 760, 500, 1200], radius=28, fill=(10, 60, 90, 225))
    d.rounded_rectangle([580, 760, 990, 1200], radius=28, fill=(55, 30, 55, 225))
    fit_text(d, "We can say", 120, 820, 46, "Bold", (220, 245, 255, 255), 350)
    fit_text(d, "tiny droplets", 120, 920, 38, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "rising air", 120, 1000, 38, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "Not in sources", 610, 820, 44, "Bold", (255, 225, 210, 255), 350)
    fit_text(d, "one fall", 610, 920, 36, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "threshold", 610, 1000, 36, "Medium", (255, 255, 255, 245), 350)


def draw_final(d):
    droplet(d, 220, 690, 13)
    fit_text(d, "tiny drops", 100, 780, 36, "Medium", (215, 245, 255, 250), 300, center=True)
    arrow(d, (360, 700), (660, 560), (255, 220, 140, 235), 12, 28)
    fit_text(d, "cloud stays up", 640, 450, 40, "Medium", (255, 245, 210, 250), 400, center=True)


DRAW = {"hook": draw_hook, "drops": draw_drops, "updraft": draw_updraft,
        "nasa": draw_nasa, "split": draw_split, "final": draw_final}


def draw_scene_image(scene, path):
    idx = {"hook": 1, "drops": 2, "updraft": 3, "nasa": 4,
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


def generate_background():
    """Queue exactly one low-memory FreeVideo cumulus clip; no fallback here."""
    sp.ensure_ytkit()
    from ytkit import freevideo
    AI_BG.mkdir(parents=True, exist_ok=True)
    record = {"date": "2026-11-30", "prompt": AI_PROMPT, "seed": AI_SEED,
              "profile": "320x576, 4.0 s, one pass, quality=fastest, base_steps=4",
              "queue_before": None, "prompt_id": None, "status": None,
              "clip": None, "error": None}
    try:
        running, pending = freevideo.queue_state()
    except Exception as exc:
        record["queue_before"] = "unavailable"
        record["error"] = (f"FreeVideo queue_state() failed; no job submitted: "
                           f"{type(exc).__name__}: {exc}")
        (AI_BG / "generation_record.json").write_text(
            json.dumps(record, indent=2), encoding="utf8")
        raise RuntimeError(record["error"]) from exc
    record["queue_before"] = [running, pending]
    print("QUEUE_BEFORE", running, pending)
    if running or pending:
        message = f"FreeVideo queue busy ({running} running, {pending} pending); no job submitted"
        record["error"] = message
        (AI_BG / "generation_record.json").write_text(json.dumps(record, indent=2), encoding="utf8")
        raise RuntimeError(message)
    graph = freevideo.graph(AI_PROMPT, 320, 576, 4.0, seed=AI_SEED,
                            quality="fastest", base_steps=4)
    response = freevideo.post("/prompt", {"prompt": graph}, timeout=90)
    pid = response.get("prompt_id")
    record["prompt_id"] = pid
    if not pid:
        message = f"FreeVideo did not return a prompt id: {response}"
        record["error"] = message
        (AI_BG / "generation_record.json").write_text(json.dumps(record, indent=2), encoding="utf8")
        raise RuntimeError(message)
    print("PROMPT_ID", pid)
    entry, status = freevideo.wait(pid, limit=1800, poll=15)
    record["status"] = status
    if entry is None:
        message = f"FreeVideo generation failed: {status}; no fallback will be used here"
        record["error"] = message
        (AI_BG / "generation_record.json").write_text(json.dumps(record, indent=2), encoding="utf8")
        raise RuntimeError(message)
    clip = freevideo.video_of(entry, output_root=FV_OUTPUT)
    if clip is None or not Path(clip).exists():
        message = f"FreeVideo produced no mp4: status={status}, outputs={entry.get('outputs')}"
        record["error"] = message
        (AI_BG / "generation_record.json").write_text(json.dumps(record, indent=2), encoding="utf8")
        raise RuntimeError(message)
    dest = AI_BG / "cloud_float_clip.mp4"
    shutil.copyfile(clip, dest)
    extract_frames(dest)
    record["clip"] = str(dest)
    (AI_BG / "generation_record.json").write_text(json.dumps(record, indent=2), encoding="utf8")
    print("BACKGROUND_NEW", dest, "from", clip)


def reuse_background():
    """Use the checked AI sky clip after a generation failure."""
    if not CHECKED_CLIP.exists():
        raise FileNotFoundError(f"checked AI clip missing: {CHECKED_CLIP}")
    AI_BG.mkdir(parents=True, exist_ok=True)
    record = json.loads((AI_BG / "generation_record.json").read_text(encoding="utf8"))
    dest = AI_BG / "cloud_float_reused_clip.mp4"
    shutil.copyfile(CHECKED_CLIP, dest)
    extract_frames(dest)
    record["reuse"] = {
        "date": "2026-11-30",
        "source": str(CHECKED_CLIP),
        "destination": str(dest),
        "reason": "generation failed before submission (FreeVideo queue endpoint unavailable); "
                  "one-job rule kept, no second generation attempted; fog-forest frames "
                  "replaced by checked sky frames after chat review found a topic mismatch",
        "asset": "checked AI-generated FreeVideo / MiniMax H3 sky clip with visible clouds, "
                 "verified in the violet and moon builds on 2026-11-27",
    }
    (AI_BG / "generation_record.json").write_text(json.dumps(record, indent=2), encoding="utf8")
    print("BACKGROUND_REUSED", dest)


def build():
    audio, starts, duration = sp.make_audio(
        SCENES, "cloud_float", out_dir=OUT, speed=SPEED)
    sp.make_srt(SCENES, starts, duration, OUT / "cloud_float.srt")
    ends = list(starts[1:]) + [duration]
    scene_lengths = sp.check_scene_lengths(starts, duration)
    sp.check_duration(duration)
    final_at = starts[5] + 1.8
    assert starts[5] < final_at < duration
    final_card = OUT / "cloud_float_overlay7.png"
    draw_scene_image(dict(FINAL_CARD, kind="finalcard"), final_card)
    entries = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"cloud_float_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        if i + 1 < len(SCENES):
            entries.append((img, ends[i] - starts[i]))
        else:
            entries += [(img, final_at - starts[i]),
                        (final_card, ends[i] - final_at),
                        (final_card, None)]
    sp.write_concat_list(entries, OUT / "cloud_float_list.txt")

    final = OUT / "cloud_float_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "cloud_float_list.txt"),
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
    elif "--reuse-bg" in sys.argv:
        reuse_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = sp.make_audio(
            SCENES, "cloud_float", out_dir=OUT, speed=SPEED)
        ends = list(starts[1:]) + [duration]
        print("WORDS", sum(len(s["narr"].split()) for s in SCENES))
        print("SCENE_LENGTHS", [round(ends[i] - starts[i], 3) for i in range(len(SCENES))])
        print("DURATION", duration)
    else:
        build()
