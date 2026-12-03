"""Build the Short: a colorless soap film shows shifting colors.

Narration: local Kokoro-82M ``af_heart``. Background: frames extracted from one
AI-generated FreeVideo / MiniMax H3 clip in ``assets/ai_soap_bubble_colors/``.
Heading cards, thin-film diagrams, arrows, labels and two-line keyword captions
are overlays on those AI frames; no vector artwork, photo, stock image or real
footage is used as the background. Music: 魔王魂 "Piano 12" at 0.06 volume.

Sources opened directly with read on 2026-11-29:
  Exploratorium (museum), "See Colors in Bubbles" / Science Explorer
      https://annex.exploratorium.edu/science-explorer/bub_dome.html
  Exploratorium (museum), "Soap Film Painting" exhibit
      https://www.exploratorium.edu/exhibits/soap-film-painting
  University of Colorado Boulder, Physics Undergraduate Labs, demo 6D30.20
      https://physicslabs.colorado.edu/demos/optics/interference/thin-films/interference-in-a-soap-film
  Michigan State University, OpenBooks, "Thin Film Interference"
      https://openbooks.lib.msu.edu/collegephysics2/chapter/thin-film-interference-2

Script: out_en/soap_bubble_colors_script.md
Target slot: 2027-01-04 21:30 JST. This build does not upload or schedule.

Optional background generation (run before the build, once):
  PYTHONPATH=E:\\yt-shorts-kit python build_soap_bubble_colors.py --generate-bg
"""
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
AI_BG = ROOT / "assets" / "ai_soap_bubble_colors"
FV_OUTPUT = Path(r"E:\FreeVideo\runtime\ComfyUI\output")

W, H, FPS = sp.W, sp.H, sp.FPS

# One 6 s vertical clip at 384x704 (low-memory one-pass profile).
FRAME_TIMES = [0.2, 1.0, 1.8, 2.6, 3.4, 4.2]
AI_SEED = 20270104
AI_PROMPT = (
    "vertical 9:16 extreme close-up macro cinematic shot of a single soap "
    "bubble thin film, iridescent swirling pastel bands sliding across the "
    "film, dark background, soft specular highlights, calm still camera, "
    "realistic AI-generated imagery, no text, no people, no logos"
)

SCENES = [
    {"narr": "Colorless soap film shows shifting color. Exploratorium says its skin is one millionth of an inch thick just before it pops.",
     "big": "Colorless film", "sub": "Shifting color — Exploratorium",
     "src": "Source: Exploratorium", "kind": "hook",
     "captions": ["No pigment", "One millionth of an inch"]},
    {"narr": "Exploratorium says light reflected from the front and back of the film overlaps.",
     "big": "Two reflections", "sub": "Front and back — Exploratorium",
     "src": "Source: Exploratorium", "kind": "reflect",
     "captions": ["Front + back", "Waves overlap"]},
    {"narr": "The University of Colorado Boulder says colored bands form and shift as the film thins under gravity.",
     "big": "Colored bands", "sub": "Film thins under gravity",
     "src": "Source: University of Colorado Boulder", "kind": "bands",
     "captions": ["Colored bands", "Shift as film thins"]},
    {"narr": "Michigan State University's physics text says different wavelengths strengthen at different thicknesses, so colors change.",
     "big": "Wavelengths", "sub": "Different wavelengths — MSU",
     "src": "Source: Michigan State University", "kind": "thickness",
     "captions": ["Film thickness", "Determines color"]},
    {"narr": "We can say reflections interfere, and color follows thickness. This bubble's exact thickness is not in our sources.",
     "big": "What we can say", "sub": "What is not in sources",
     "src": "Original paper: not checked", "kind": "split",
     "captions": ["Reflections interfere", "Exact value: not in sources"]},
    {"narr": "A colorless film, shifting color — made by its own thickness.",
     "big": "Thin-film color", "sub": "Not a pigment",
     "src": "Source: Exploratorium / Colorado / Michigan State", "kind": "final",
     "captions": ["Film thickness", "Determines color"]},
]
FINAL_CARD = dict(SCENES[-1], sub="Original paper: not checked",
                  src="Source: Exploratorium / Colorado / Michigan State")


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


def film_lines(d, y1=790, y2=1260, gap=18):
    d.line([(540 - gap, y1), (540 - gap, y2)], fill=(205, 235, 255, 235), width=8)
    d.line([(540 + gap, y1), (540 + gap, y2)], fill=(205, 235, 255, 235), width=8)


def draw_hook(d):
    film_lines(d, gap=12)
    for i, c in enumerate([(255, 190, 210, 225), (170, 235, 220, 225),
                           (190, 205, 255, 225), (255, 225, 170, 225)]):
        d.line([(510, 850 + i * 95), (570, 850 + i * 95)], fill=c, width=9)
    arrow(d, (250, 1040), (420, 1040), (255, 215, 140, 235), 14, 28)
    fit_text(d, "soap film", 250, 1075, 34, "Regular", (255, 225, 190, 245), 260, center=True)


def draw_reflect(d):
    film_lines(d)
    arrow(d, (230, 900), (490, 900), (120, 220, 255, 245), 14, 28)
    arrow(d, (590, 900), (850, 900), (120, 220, 255, 245), 14, 28)
    arrow(d, (490, 1120), (230, 1120), (255, 215, 140, 245), 14, 28)
    arrow(d, (590, 1120), (850, 1120), (255, 215, 140, 245), 14, 28)
    fit_text(d, "front", 250, 1180, 34, "Regular", (190, 230, 255, 245), 220, center=True)
    fit_text(d, "back", 610, 1180, 34, "Regular", (255, 225, 170, 245), 220, center=True)


def draw_bands(d):
    colors = [(255, 190, 210, 235), (255, 225, 170, 235), (170, 235, 200, 235),
              (170, 215, 255, 235), (215, 190, 255, 235)]
    for i, c in enumerate(colors):
        d.rounded_rectangle([210, 830 + i * 82, 870, 872 + i * 82], radius=16, fill=c)
    arrow(d, (900, 850), (900, 1200), (255, 215, 140, 245), 14, 28)
    fit_text(d, "thins", 760, 1210, 34, "Regular", (255, 225, 190, 245), 280, center=True)


def draw_thickness(d):
    d.line([(200, 1260), (860, 850)], fill=(205, 235, 255, 235), width=9)
    d.line([(200, 1300), (860, 890)], fill=(205, 235, 255, 235), width=9)
    for i, c in enumerate([(255, 190, 210, 235), (255, 225, 170, 235),
                           (170, 235, 200, 235), (170, 215, 255, 235)]):
        d.rounded_rectangle([250 + i * 155, 1030 - i * 42, 390 + i * 155, 1075 - i * 42],
                            radius=14, fill=c)
    fit_text(d, "thicker", 170, 1330, 34, "Regular", (190, 230, 255, 245), 260, center=True)
    fit_text(d, "thinner", 700, 800, 34, "Regular", (255, 225, 190, 245), 260, center=True)


def draw_split(d):
    d.rounded_rectangle([90, 760, 500, 1200], radius=28, fill=(10, 60, 90, 225))
    d.rounded_rectangle([580, 760, 990, 1200], radius=28, fill=(55, 30, 55, 225))
    fit_text(d, "We can say", 120, 820, 46, "Bold", (220, 245, 255, 255), 350)
    fit_text(d, "reflections", 120, 920, 38, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "interfere; thickness", 110, 1000, 32, "Medium", (255, 255, 255, 245), 370)
    fit_text(d, "Not in sources", 610, 820, 46, "Bold", (255, 225, 210, 255), 350)
    fit_text(d, "this bubble's", 610, 920, 38, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "exact thickness", 610, 1000, 34, "Medium", (255, 255, 255, 245), 350)


def draw_final(d):
    film_lines(d, y1=780, y2=1300, gap=14)
    arrow(d, (180, 1030), (410, 1030), (255, 215, 140, 245), 16, 32)
    fit_text(d, "thickness", 170, 1070, 36, "Medium", (255, 225, 170, 245), 280, center=True)
    fit_text(d, "to color", 620, 1070, 36, "Medium", (255, 225, 170, 245), 280, center=True)
    arrow(d, (430, 1030), (600, 1030), (255, 215, 140, 245), 16, 32)


DRAW = {"hook": draw_hook, "reflect": draw_reflect, "bands": draw_bands,
        "thickness": draw_thickness, "split": draw_split, "final": draw_final}


def draw_scene_image(scene, path):
    idx = {"hook": 1, "reflect": 2, "bands": 3,
           "thickness": 4, "split": 5, "final": 6}[scene["kind"]]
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
    """Queue one low-memory FreeVideo clip; never substitute other media."""
    sp.ensure_ytkit()
    from ytkit import freevideo
    AI_BG.mkdir(parents=True, exist_ok=True)
    running, pending = freevideo.queue_state()
    print("QUEUE_BEFORE", running, pending)
    if running or pending:
        raise RuntimeError(f"FreeVideo queue busy ({running} running, {pending} pending)")
    graph = freevideo.graph(AI_PROMPT, 384, 704, 6.0, seed=AI_SEED,
                            quality="fast", base_steps=6)
    response = freevideo.post("/prompt", {"prompt": graph}, timeout=90)
    pid = response.get("prompt_id")
    if not pid:
        raise RuntimeError(f"FreeVideo did not return a prompt id: {response}")
    print("PROMPT_ID", pid)
    entry, status = freevideo.wait(pid, limit=1800, poll=15)
    if entry is None:
        raise RuntimeError(f"FreeVideo generation failed: {status}")
    clip = freevideo.video_of(entry, output_root=FV_OUTPUT)
    if clip is None or not Path(clip).exists():
        raise RuntimeError(f"FreeVideo produced no mp4: {entry.get('outputs')}")
    dest = AI_BG / "soap_bubble_colors_clip.mp4"
    shutil.copyfile(clip, dest)
    extract_frames(dest)


def build():
    audio, starts, duration = sp.make_audio(SCENES, "soap_bubble_colors",
                                            out_dir=OUT)
    sp.make_srt(SCENES, starts, duration, OUT / "soap_bubble_colors.srt")
    ends = list(starts[1:]) + [duration]
    scene_lengths = sp.check_scene_lengths(starts, duration)
    sp.check_duration(duration)
    final_at = starts[5] + 1.8
    assert starts[5] < final_at < duration
    final_card = OUT / "soap_bubble_colors_overlay7.png"
    draw_scene_image(FINAL_CARD, final_card)
    entries = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"soap_bubble_colors_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        if i + 1 < len(SCENES):
            entries.append((img, ends[i] - starts[i]))
        else:
            entries += [(img, final_at - starts[i]),
                        (final_card, ends[i] - final_at),
                        (final_card, None)]
    sp.write_concat_list(entries, OUT / "soap_bubble_colors_list.txt")

    final = OUT / "soap_bubble_colors_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "soap_bubble_colors_list.txt"),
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
    print("SCENE_SPANS", [round(x, 3) for x in scene_lengths])
    print("DURATION", duration)
    print("FINAL_CARD_AT", final_at)


if __name__ == "__main__":
    if "--generate-bg" in sys.argv:
        generate_background()
    else:
        build()
