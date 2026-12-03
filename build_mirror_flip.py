"""Build the Short: a mirror reverses front and back, not left and right.

Narration: local Kokoro-82M ``af_heart``. Background: frames extracted from one
AI-generated FreeVideo / MiniMax H3 clip in ``assets/ai_mirror_flip/``, showing a
mirror plane. Heading cards, arrow/label overlays and two-line keyword captions
are drawn on those AI frames; no vector artwork, photo, stock image or real
footage is used as the background. Music: 魔王魂 "Piano 12" at 0.06 volume.

Sources opened directly on 2026-11-29:
  Exploratorium, Science Snack "Mirror Reversal"
      https://www.exploratorium.edu/snacks/mirror-reversal
  Purdue University, Department of Physics and Astronomy, Demo 7A-03
      https://www.physics.purdue.edu/demos/display_page.php?item=7A-03
  Physics FAQ, University of California, Riverside, "Do Mirrors Reverse Left and Right?"
      https://math.ucr.edu/home/baez/physics/General/Mirrors/mirrors.html

Script: out_en/mirror_flip_script.md
Target slot: 2026-12-30 21:30 JST. This build does not upload or schedule.

Optional background generation (run before build, once):
  PYTHONPATH=E:\\yt-shorts-kit python build_mirror_flip.py --generate-bg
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
AI_BG = ROOT / "assets" / "ai_mirror_flip"
FV_OUTPUT = Path(r"E:\FreeVideo\runtime\ComfyUI\output")
W, H, FPS = sp.W, sp.H, sp.FPS

# One 6 s vertical clip at 384x704 (low-memory one-pass profile).
FRAME_TIMES = [0.2, 1.0, 1.8, 2.6, 3.4, 4.2]
AI_SEED = 20261230
AI_PROMPT = (
    "vertical 9:16 cinematic shot of a tall silver wall mirror in a softly lit "
    "minimal room, subtle cool reflections on the glass, calm still camera, "
    "realistic AI-generated imagery, no text, no people, no logos"
)

SCENES = [
    {"narr": "A mirror reverses one direction: front and back, not left and right. Exploratorium and UC Riverside agree.",
     "big": "Mirror reversal", "sub": "One direction: front/back",
     "src": "Source: Exploratorium / UC Riverside",
     "kind": "reverse", "captions": ["Not left ↔ right", "Front ↔ back — one direction"]},
    {"narr": "Point at the mirror. Your reflection points back. That is the change.",
     "big": "Try it", "sub": "Point toward the mirror", "src": "Demo: Purdue University",
     "kind": "point", "captions": ["Point at mirror", "Image points back"]},
    {"narr": "Purdue University says the front to back reversal is real; the left right swap is our interpretation.",
     "big": "Our interpretation", "sub": "Bilateral symmetry — Purdue",
     "src": "Source: Purdue University",
     "kind": "interpretation", "captions": ["Front/back is real", "Left/right: our reading"]},
    {"narr": "The Exploratorium says text looks reversed because you see its backside, back to front, not side to side.",
     "big": "Reading text", "sub": "Back to front — Exploratorium",
     "src": "Source: Exploratorium",
     "kind": "text", "captions": ["Text reversed", "Backside — not sideways"]},
    {"narr": "We can say: front and back reverse. We cannot say why your brain reads left and right; not in the pages we checked.",
     "big": "What we can say", "sub": "What is not in sources",
     "src": "Original paper: not checked",
     "kind": "split", "captions": ["Front/back reverse", "Brain's choice: not in sources"]},
    {"narr": "A mirror does not swap left and right. It reverses front and back.",
     "big": "Front ↔ back", "sub": "Not left ↔ right",
     "src": "Source: Exploratorium / Purdue",
     "kind": "final", "captions": ["No left-right swap", "Front ↔ back"]},
]
FINAL_CARD = dict(SCENES[-1], sub="Original paper: not checked",
                  src="Source: Exploratorium / UC Riverside / Purdue")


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
    shade = Image.new("RGBA", (W, H), (4, 16, 38, 64))
    return Image.alpha_composite(img, shade)


def mirror_plane(d, x=540, y1=720, y2=1260):
    d.line([(x, y1), (x, y2)], fill=(205, 235, 255, 235), width=10)
    for y in range(y1 + 10, y2, 34):
        d.line([(x - 26, y + 16), (x, y)], fill=(150, 195, 235, 150), width=5)


def draw_reverse(d):
    mirror_plane(d)
    arrow(d, (300, 1000), (480, 1000), (120, 220, 255, 245), 16, 32)
    arrow(d, (600, 1000), (790, 1000), (255, 215, 140, 245), 16, 32)
    fit_text(d, "point in", 290, 1040, 32, "Regular", (190, 230, 255, 245), 210, center=True)
    fit_text(d, "points back", 610, 1040, 32, "Regular", (255, 225, 170, 245), 210, center=True)


def draw_point(d):
    mirror_plane(d)
    arrow(d, (300, 1060), (500, 1060), (120, 220, 255, 245), 16, 32)
    arrow(d, (590, 1060), (790, 1060), (255, 215, 140, 245), 16, 32)
    fit_text(d, "point in", 290, 1100, 32, "Regular", (190, 230, 255, 245), 220, center=True)
    fit_text(d, "points back", 600, 1100, 32, "Regular", (255, 225, 170, 245), 220, center=True)


def draw_interpretation(d):
    d.rounded_rectangle([110, 780, 480, 1140], radius=28, fill=(10, 60, 90, 225))
    d.rounded_rectangle([600, 780, 970, 1140], radius=28, fill=(55, 30, 55, 225))
    fit_text(d, "mirror", 130, 830, 42, "Bold", (220, 245, 255, 255), 330, center=True)
    fit_text(d, "front/back", 130, 930, 36, "Medium", (255, 255, 255, 245), 330, center=True)
    fit_text(d, "our reading", 620, 830, 42, "Bold", (255, 225, 210, 255), 330, center=True)
    fit_text(d, "left/right", 620, 930, 36, "Medium", (255, 255, 255, 245), 330, center=True)
    arrow(d, (490, 1000), (590, 1000), (255, 205, 120, 235), 14, 26)


def draw_text(d):
    fit_text(d, "CAR", 150, 840, 110, "Bold", (235, 250, 255, 250), 330, center=True)
    fit_text(d, "RAC", 620, 840, 110, "Bold", (255, 225, 180, 250), 330, center=True)
    arrow(d, (520, 940), (520, 1180), (255, 205, 120, 235), 14, 28)
    fit_text(d, "back side", 380, 1200, 34, "Regular", (255, 225, 190, 245), 340, center=True)


def draw_split(d):
    d.rounded_rectangle([90, 760, 500, 1200], radius=28, fill=(10, 60, 90, 225))
    d.rounded_rectangle([580, 760, 990, 1200], radius=28, fill=(55, 30, 55, 225))
    fit_text(d, "We can say", 120, 820, 46, "Bold", (220, 245, 255, 255), 350)
    fit_text(d, "front/back", 120, 920, 38, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "reverse", 120, 1000, 38, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "Not in sources", 610, 820, 46, "Bold", (255, 225, 210, 255), 350)
    fit_text(d, "why brain", 610, 920, 38, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "reads left/right", 610, 1000, 34, "Medium", (255, 255, 255, 245), 350, center=True)


def draw_final(d):
    mirror_plane(d, y1=760, y2=1300)
    arrow(d, (590, 1030), (800, 1030), (255, 215, 140, 245), 16, 32)
    fit_text(d, "front ↔ back", 590, 1070, 38, "Medium", (255, 225, 170, 245), 340, center=True)


DRAW = {"reverse": draw_reverse, "point": draw_point,
        "interpretation": draw_interpretation, "text": draw_text,
        "split": draw_split, "final": draw_final}


def draw_scene_image(scene, path):
    idx = {"reverse": 1, "point": 2, "interpretation": 3,
           "text": 4, "split": 5, "final": 6}[scene["kind"]]
    img = ai_background(idx)
    d = ImageDraw.Draw(img, "RGBA")
    DRAW[scene["kind"]](d)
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
    print("AI_FRAMES", [str(AI_BG / f"bg{i}.png") for i in range(1, 7)])


def generate_background():
    """Queue exactly one low-memory FreeVideo clip; never fall back to artwork."""
    sp.ensure_ytkit()
    from ytkit import freevideo
    AI_BG.mkdir(parents=True, exist_ok=True)
    running, pending = freevideo.queue_state()
    print("QUEUE_BEFORE", running, pending)
    graph = freevideo.graph(AI_PROMPT, 384, 704, 6.0, seed=AI_SEED,
                            quality="fast", base_steps=6)
    response = freevideo.post("/prompt", {"prompt": graph}, timeout=90)
    pid = response.get("prompt_id")
    if not pid:
        raise RuntimeError(f"FreeVideo did not return a prompt id: {response}")
    print("PROMPT_ID", pid)
    entry, status = freevideo.wait(pid, limit=1800, poll=15)
    if entry is None:
        raise RuntimeError(f"FreeVideo generation failed: {status}. "
                           "No substitute background will be used.")
    clip = freevideo.video_of(entry, output_root=FV_OUTPUT)
    if clip is None or not Path(clip).exists():
        raise RuntimeError(f"FreeVideo produced no mp4: {entry.get('outputs')}")
    dest = AI_BG / "mirror_flip_clip.mp4"
    shutil.copyfile(clip, dest)
    extract_frames(dest)


def build():
    audio, starts, duration = sp.make_audio(SCENES, "mirror_flip", out_dir=OUT)
    sp.make_srt(SCENES, starts, duration, OUT / "mirror_flip.srt")
    ends = list(starts[1:]) + [duration]
    final_at = starts[5] + 1.8
    assert starts[5] < final_at < duration
    final_card = OUT / "mirror_flip_overlay7.png"
    draw_scene_image(FINAL_CARD, final_card)
    entries = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"mirror_flip_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        if i + 1 < len(SCENES):
            entries.append((img, ends[i] - starts[i]))
        else:
            entries += [(img, final_at - starts[i]),
                        (final_card, ends[i] - final_at),
                        (final_card, None)]
    sp.write_concat_list(entries, OUT / "mirror_flip_list.txt")

    final = OUT / "mirror_flip_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "mirror_flip_list.txt"),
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
