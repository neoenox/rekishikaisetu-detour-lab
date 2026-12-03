"""Build the Short: why solid ice floats in liquid water.

Narration: local Kokoro-82M ``af_heart``. Background: frames extracted from one
AI-generated FreeVideo / MiniMax H3 clip in ``assets/ai_ice_floats/``. Heading
cards, arrows, lattice sketches and two-line keyword captions are overlays on
those AI frames; no vector artwork, photo, stock image or real footage is used
as the background. Music: 魔王魂 "Piano 12" at 0.06 volume.

Sources opened directly on 2026-11-29:
  USGS Water Science School, Water Density
      https://www.usgs.gov/water-science-school/science/water-density
  Penn State, EARTH 111 Thermal Expansion and Density
      https://courses.ems.psu.edu/earth111/node/842
  (mirror checked) SERC / InTeGrate, Thermal Expansion and Density
      https://serc.carleton.edu/integrate/teaching_materials/water_science_society/student_materials/842

Script: out_en/ice_floats_script.md
Target slot: 2026-12-21 21:30 JST. This build does not upload or schedule.

Optional background generation (run before build, once):
  PYTHONPATH=E:\\yt-shorts-kit python build_ice_floats.py --generate-bg
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import shorts_pipeline as sp
from detour_ffmpeg import ffmpeg as _ffmpeg
FFMPEG = _ffmpeg()

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_ice_floats"
W, H, FPS = sp.W, sp.H, sp.FPS

# The source clip is 5 s at 384x704 (low-memory setting). These offsets give six distinct frames.
FRAME_TIMES = [0.2, 1.0, 1.8, 2.6, 3.4, 4.2]
BG_PROMPT = (
    "vertical 9:16 cinematic macro shot of clear ice cubes slowly floating and "
    "turning in dark blue water, soft cold light, gentle ripples, realistic "
    "AI-generated imagery, no text, no people, no logos"
)

SCENES = [
    {"narr": "Most solids sink, but ice floats: the United States Geological Survey says freezing cuts its density by about 9 percent.",
     "big": "Ice floats", "sub": "Density about 9% lower (USGS)", "src": "Source: USGS",
     "kind": "float", "captions": ["Most solids sink", "Ice floats — about 9% less dense"]},
    {"narr": "Penn State points to the crystal, not the weight.",
     "big": "Look inside", "sub": "Crystal structure", "src": "Source: Penn State",
     "kind": "inside", "captions": ["Not the weight", "The crystal"]},
    {"narr": "Penn State says water expands when it freezes; its volume is a little over 9 percent greater.",
     "big": "Water expands", "sub": "Volume over 9% — Penn State", "src": "Source: Penn State",
     "kind": "expand", "captions": ["Water expands", "Volume over 9%"]},
    {"narr": "The United States Geological Survey and Penn State describe a regular lattice that holds molecules farther apart.",
     "big": "Open lattice", "sub": "Molecules spread out", "src": "Source: USGS / Penn State",
     "kind": "lattice", "captions": ["Open lattice", "USGS / Penn State"]},
    {"narr": "So we can say ice is less dense and floats. We cannot say the exact density of this ice; that is not in the pages we checked.",
     "big": "What we can say", "sub": "What is not in sources", "src": "Original paper: not checked",
     "kind": "summary", "captions": ["Less dense → floats", "Exact density: not in sources"]},
    {"narr": "Most solids sink. Ice floats. Water expands when it freezes.",
     "big": "Ice floats", "sub": "Water expands when it freezes",
     "src": "Source: USGS / Penn State", "kind": "final",
     "captions": ["Ice floats", "Water expands"]},
]
FINAL_CARD = dict(SCENES[-1])


fit_text = sp.fit_text
arrow = sp.arrow


def ai_background(idx):
    path = AI_BG / f"bg{idx}.png"
    if not path.exists():
        raise FileNotFoundError(f"missing AI background frame: {path}")
    img = Image.open(path).convert("RGBA").resize((W, H), Image.LANCZOS)
    shade = Image.new("RGBA", (W, H), (3, 18, 44, 58))
    return Image.alpha_composite(img, shade)


def waterline(d, y=1160):
    d.line([(90, y), (990, y)], fill=(190, 235, 255, 190), width=7)
    fit_text(d, "water line", 850, y + 18, 28, "Regular", (190, 230, 255, 220), 180)


def draw_float(d):
    waterline(d)
    d.rounded_rectangle([370, 940, 710, 1160], radius=36,
                        fill=(225, 245, 255, 180), outline=(255, 255, 255, 230), width=5)
    arrow(d, (540, 1040), (540, 650), (255, 220, 150, 245), 16, 32)
    d.rounded_rectangle([330, 600, 750, 740], radius=24, fill=(2, 18, 45, 225))
    fit_text(d, "about 9%", 350, 635, 52, "Bold", (255, 240, 180, 255), 380, center=True)


def draw_inside(d):
    waterline(d, 1320)
    for x, y in [(310, 1080), (420, 1010), (540, 1090), (660, 1010), (770, 1080),
                 (370, 900), (490, 850), (610, 850), (730, 900)]:
        d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=(180, 230, 255, 220))
    arrow(d, (540, 1240), (540, 1000), (120, 220, 255, 235), 14, 28)
    fit_text(d, "molecules", 120, 1350, 36, "Regular", (205, 235, 255, 245), 360)


def draw_expand(d):
    d.rounded_rectangle([360, 900, 720, 1160], radius=24,
                        fill=(190, 225, 250, 70), outline=(200, 235, 255, 220), width=5)
    d.rounded_rectangle([300, 600, 780, 880], radius=30,
                        fill=(225, 245, 255, 105), outline=(255, 255, 255, 235), width=5)
    arrow(d, (540, 1180), (540, 520), (255, 205, 120, 245), 16, 30)
    d.rounded_rectangle([330, 1220, 750, 1340], radius=22, fill=(2, 18, 45, 225))
    fit_text(d, "liquid → ice", 350, 1250, 44, "Bold", (255, 255, 255, 255), 380, center=True)


def draw_lattice(d):
    pts = [(540, 660), (700, 750), (700, 930), (540, 1020), (380, 930), (380, 750)]
    for i, p in enumerate(pts):
        q = pts[(i + 1) % len(pts)]
        d.line([p, q], fill=(180, 235, 255, 235), width=10)
        d.ellipse([p[0] - 18, p[1] - 18, p[0] + 18, p[1] + 18], fill=(245, 252, 255, 245))
    d.line([(540, 660), (540, 1020)], fill=(150, 210, 250, 170), width=6)
    d.line([(380, 750), (700, 930)], fill=(150, 210, 250, 170), width=6)
    d.line([(700, 750), (380, 930)], fill=(150, 210, 250, 170), width=6)
    arrow(d, (540, 1200), (540, 1060), (255, 205, 120, 235), 12, 24)
    fit_text(d, "farther apart", 360, 1230, 36, "Regular", (255, 225, 190, 245), 360, center=True)


def draw_summary(d):
    d.rounded_rectangle([90, 700, 500, 1140], radius=28, fill=(10, 60, 90, 225))
    d.rounded_rectangle([580, 700, 990, 1140], radius=28, fill=(55, 30, 55, 225))
    fit_text(d, "We can say", 120, 760, 46, "Bold", (220, 245, 255, 255), 350)
    fit_text(d, "Less dense", 120, 860, 38, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "Ice floats", 120, 940, 38, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "Not in sources", 610, 760, 46, "Bold", (255, 225, 210, 255), 350)
    fit_text(d, "Exact density", 610, 860, 38, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "of this ice", 610, 940, 38, "Medium", (255, 255, 255, 245), 350)


def draw_final(d):
    draw_float(d)
    d.rounded_rectangle([300, 800, 780, 900], radius=22, fill=(2, 18, 45, 225))
    fit_text(d, "Water expands", 320, 826, 40, "Medium", (255, 225, 190, 255), 440, center=True)


DRAW = {"float": draw_float, "inside": draw_inside, "expand": draw_expand,
        "lattice": draw_lattice, "summary": draw_summary, "final": draw_final}


def draw_scene_image(scene, path):
    idx = {"float": 1, "inside": 2, "expand": 3,
           "lattice": 4, "summary": 5, "final": 6}[scene["kind"]]
    img = ai_background(idx)
    d = ImageDraw.Draw(img, "RGBA")
    DRAW[scene["kind"]](d)
    sp.draw_chrome(d, scene["big"], scene["sub"], scene["src"],
                   scene["captions"])
    img.save(path)


def generate_background():
    """Queue one low-memory FreeVideo clip and extract six AI background frames.

    Queues one job on the existing server; ComfyUI serializes the queue. Uses the one-pass ``fast``
    profile (6 steps, no refine/upscale) at 384x704 to limit memory use.
    """
    import os
    import time
    sp.ensure_ytkit()
    from ytkit import freevideo as fv

    running, pending = fv.queue_state()
    if running or pending:
        print(f"FreeVideo queue busy ({running} running, {pending} pending); "
              "queuing this one job behind it on the existing server")
    AI_BG.mkdir(parents=True, exist_ok=True)
    clip = AI_BG / "ice_floats_clip.mp4"
    output_root = Path(os.environ.get(
        "FREEVIDEO_OUTPUT_ROOT", r"E:\FreeVideo\runtime\ComfyUI\output"))
    start_time = time.time() - 5
    graph = fv.graph(BG_PROMPT, 384, 704, 5, seed=20261221, quality="fast")
    pid = fv.post("/prompt", {"prompt": graph})["prompt_id"]
    entry, status = fv.wait(pid, limit=3600, poll=15)
    if entry is None:
        raise RuntimeError(f"FreeVideo generation failed: {status}")
    videos = [p for p in output_root.rglob("*.mp4")
              if p.stat().st_mtime >= start_time]
    video = max(videos, key=lambda p: p.stat().st_mtime) if videos else fv.video_of(entry)
    if video is None or not Path(video).exists():
        raise RuntimeError(f"FreeVideo returned no mp4: {status}")
    cmd = [FFMPEG, "-y", "-i", str(video), str(clip)]
    subprocess.run(cmd, check=True, capture_output=True)
    for i, t in enumerate(FRAME_TIMES, 1):
        frame = AI_BG / f"bg{i}.png"
        cmd = [FFMPEG, "-y", "-ss", str(t), "-i", str(clip),
               "-frames:v", "1", "-vf", f"scale={W}:{H}", str(frame)]
        subprocess.run(cmd, check=True, capture_output=True)
    print("AI_PROMPT_ID", pid)
    print("AI_CLIP", clip)
    print("AI_FRAMES", [str(AI_BG / f"bg{i}.png") for i in range(1, 7)])


def build():
    audio, starts, duration = sp.make_audio(
        SCENES, "ice_floats", out_dir=OUT, preserve=True)
    sp.make_srt(SCENES, starts, duration, OUT / "ice_floats.srt")
    ends = list(starts[1:]) + [duration]
    final_at = starts[5] + 1.8
    assert starts[5] < final_at < duration
    final_card = OUT / "ice_floats_overlay7.png"
    draw_scene_image(FINAL_CARD, final_card)
    entries = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"ice_floats_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        if i + 1 < len(SCENES):
            entries.append((img, ends[i] - starts[i]))
        else:
            entries += [(img, final_at - starts[i]),
                        (final_card, ends[i] - final_at),
                        (final_card, None)]
    sp.write_concat_list(entries, OUT / "ice_floats_list.txt")

    final = OUT / "ice_floats_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "ice_floats_list.txt"),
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
    print("DURATION", duration)
    print("FINAL_CARD_AT", final_at)
    sp.check_duration(duration)


if __name__ == "__main__":
    if "--generate-bg" in sys.argv:
        generate_background()
    else:
        build()
