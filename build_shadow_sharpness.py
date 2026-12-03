"""Build the Short: a shadow gets sharper with a smaller light.

Title: "A Shadow Gets Sharper With a Smaller Light #Shorts" (no question mark).
Slot: 2027-01-08 21:30 JST. Narration: local Kokoro-82M `af_heart`.
Background: seven frames from a parent-supplied AI clip generated with
FreeVideo (MiniMax H3), `assets/ai_shadow_sharpness/shadow_sharpness_clip.mp4`
(ComfyUI prompt `e7ece610-a07f-47ed-a00f-96752bfedf49`, 320x576/4 s/fastest);
one frame per scene and the closing card. Heading/source cards, arrows, labels
and two-line keyword captions are overlays on those AI frames. Music: 魔王魂
"Piano 12", not synthetic, mixed low.

Sources opened directly with `read` on 2026-11-29:
  NASA Science, "Why Do Eclipses Happen?" (14 Oct 2022)
      https://science.nasa.gov/eclipses/geometry
  University of Colorado Boulder, Physics Undergraduate Labs, "Shadows"
      https://physicslabs.colorado.edu/demos/optics/geometrical-optics/straight-line-propagation/shadows
  Exploratorium, "Eclipses of the Ring Light" (16 Nov 2023)
      https://www.exploratorium.edu/snacks/eclipses-ring-light
  The University of Texas at Austin, "Law of Geometric Propagation" (read only;
      not used for a spoken claim)
      https://farside.ph.utexas.edu/teaching/316/lectures/node126.html
All are first-party pages, not the original research paper.
We did not check the original paper. The opening number (400 times) comes from
the checked NASA page; it is not our calculation.

Usage:
  python build_shadow_sharpness.py --generate-bg    # not used; parent supplied frames
  python build_shadow_sharpness.py --measure       # narration timing only
  python build_shadow_sharpness.py                 # build final video once
"""
import argparse
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

import shorts_pipeline as sp
from detour_ffmpeg import ffmpeg as _ffmpeg
FFMPEG = _ffmpeg()

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_shadow_sharpness"
W, H, FPS = sp.W, sp.H, sp.FPS

FV_OUTPUT = Path(r"E:\FreeVideo\runtime\ComfyUI\output")
AI_PROMPT = (
    "Vertical 9:16 cinematic close-up experiment in a dark studio: one tiny "
    "bright bulb and one large soft glowing panel side by side, a simple "
    "upright wooden block between them and a pale white wall, the bulb casting "
    "a razor-sharp dark shadow with a crisp edge, the wide panel casting a "
    "soft blurred shadow with a gradual edge, faint light cones in clean air, "
    "minimal composition, no people, no text, no logos, no diagrams"
)
AI_SEED = 2026122909
FRAME_TIMES = [0.3, 1.1, 1.9, 2.7, 3.5, 4.3, 5.1]

SCENES = [
    {"narr": "Sharp or blurry — NASA: the Sun is 400 times bigger than the Moon, yet looks the same size.",
     "big": "Sharp or blurry", "sub": "400x — NASA",
     "src": "Source: NASA Science", "kind": "sharp",
     "captions": ["Sharp or blurry", "400x — NASA"]},
    {"narr": "University of Colorado Boulder: point sources cast sharp shadows.",
     "big": "Point source", "sub": "Sharp edge — CU Boulder",
     "src": "Source: Univ. of Colorado Boulder", "kind": "point",
     "captions": ["Point source", "Sharp edge — CU Boulder"]},
    {"narr": "The Exploratorium museum says a wide glowing source acts like many small ones; all blocked, umbra; partly blocked, penumbra.",
     "big": "Many small sources", "sub": "Umbra / penumbra",
     "src": "Source: Exploratorium", "kind": "many",
     "captions": ["Many small sources", "Umbra / penumbra"]},
    {"narr": "That lab wraps a bulb in foil with a pinhole; sharp shadows return.",
     "big": "Foil + pinhole", "sub": "Point source again",
     "src": "Source: CU Boulder", "kind": "pinhole",
     "captions": ["Foil + pinhole", "Point source again"]},
    {"narr": "We can say: light size changes the edge. Not in checked sources: the paper's result. We did not check it.",
     "big": "We can say", "sub": "What is not in sources",
     "src": "Evidence limit", "kind": "split",
     "captions": ["Light size", "Not in sources"]},
    {"narr": "Smaller light, sharper shadow. We did not check the original paper.",
     "big": "Smaller light", "sub": "Sharper shadow",
     "src": "Original paper: not checked", "kind": "close",
     "captions": ["Smaller light", "Sharper shadow"]},
]
FINAL_CARD = {
    "big": "Smaller light", "sub": "Sharper shadow",
    "src": "Original paper: not checked", "kind": "final",
    "captions": ["Smaller light", "Sharper shadow"],
}


fit_text = sp.fit_text
arrow = sp.arrow


def generate_ai_background():
    """Queue exactly one low-memory FreeVideo clip; never fall back to artwork."""
    sp.ensure_ytkit()
    from ytkit import freevideo
    AI_BG.mkdir(parents=True, exist_ok=True)
    print("QUEUE_BEFORE", freevideo.queue_state())
    graph = freevideo.graph(AI_PROMPT, 384, 704, 6.0, seed=AI_SEED,
                            quality="fast", base_steps=6)
    response = freevideo.post("/prompt", {"prompt": graph}, timeout=90)
    pid = response.get("prompt_id")
    if not pid:
        raise RuntimeError(f"FreeVideo did not return a prompt id: {response}")
    print("PROMPT_ID", pid)
    entry, status = freevideo.wait(pid, limit=1800, poll=15)
    if entry is None:
        raise RuntimeError(
            f"FreeVideo generation failed: {status}; queue={freevideo.queue_state()}. "
            "No substitute background will be used."
        )
    clip = freevideo.video_of(entry, output_root=FV_OUTPUT)
    if clip is None or not Path(clip).exists():
        raise RuntimeError(
            f"FreeVideo produced no mp4: {entry.get('outputs')}; "
            f"queue={freevideo.queue_state()}. No substitute background will be used."
        )
    dest = AI_BG / "fv_clip.mp4"
    shutil.copyfile(clip, dest)
    print("AI_CLIP", dest)
    extract_frames(dest)


def extract_frames(clip):
    AI_BG.mkdir(parents=True, exist_ok=True)
    for idx, t in enumerate(FRAME_TIMES, 1):
        target = AI_BG / f"bg{idx}.png"
        cmd = [FFMPEG, "-y", "-ss", f"{t:.2f}", "-i", str(clip),
               "-frames:v", "1", "-vf", f"scale={W}:{H}", str(target)]
        subprocess.run(cmd, check=True, capture_output=True)
    print("AI_FRAMES", len(FRAME_TIMES), AI_BG)


def ai_background(idx):
    path = AI_BG / f"bg{idx}.png"
    if not path.exists():
        raise FileNotFoundError(
            f"missing AI background frame: {path}. Run --generate-bg first; "
            "no vector or photo substitute is allowed."
        )
    img = Image.open(path).convert("RGBA").resize((W, H), Image.LANCZOS)
    shade = Image.new("RGBA", (W, H), (4, 14, 32, 66))
    return Image.alpha_composite(img, shade)


def draw_sharp(d):
    arrow(d, (330, 1240), (330, 930), (255, 220, 150, 240), 10, 24)
    arrow(d, (760, 1240), (760, 930), (150, 215, 255, 220), 10, 24)
    fit_text(d, "sharp", 220, 1270, 36, "Medium", (255, 230, 175, 250), 220)
    fit_text(d, "blurry", 650, 1270, 36, "Medium", (180, 225, 255, 250), 220)


def draw_point(d):
    d.ellipse([520, 930, 560, 970], fill=(255, 240, 190, 250))
    arrow(d, (540, 920), (540, 1230), (255, 230, 160, 235), 10, 24)
    fit_text(d, "one point", 610, 970, 34, "Regular", (255, 235, 195, 245), 270)
    fit_text(d, "one edge", 610, 1200, 34, "Regular", (215, 240, 255, 245), 270)


def draw_many(d):
    d.ellipse([400, 960, 440, 1000], fill=(255, 235, 185, 245))
    d.ellipse([640, 960, 680, 1000], fill=(255, 235, 185, 245))
    arrow(d, (420, 1010), (420, 1240), (255, 230, 165, 230), 9, 22)
    arrow(d, (660, 1010), (660, 1240), (150, 215, 255, 220), 9, 22)
    fit_text(d, "umbra", 300, 1270, 34, "Medium", (255, 235, 190, 245), 240)
    fit_text(d, "penumbra", 580, 1270, 34, "Medium", (185, 225, 255, 245), 300)


def draw_pinhole(d):
    d.ellipse([520, 940, 560, 980], fill=(255, 245, 210, 250))
    arrow(d, (540, 990), (540, 1250), (255, 235, 175, 235), 10, 24)
    fit_text(d, "pinhole", 615, 1010, 34, "Regular", (255, 235, 195, 245), 280)
    fit_text(d, "sharp again", 615, 1190, 34, "Regular", (215, 240, 255, 245), 300)


def draw_split(d):
    d.rounded_rectangle([100, 800, 500, 1240], radius=28, fill=(10, 60, 90, 215))
    d.rounded_rectangle([580, 800, 980, 1240], radius=28, fill=(55, 30, 55, 215))
    fit_text(d, "We can say", 130, 860, 42, "Bold", (220, 245, 255, 255), 330)
    fit_text(d, "Light size", 130, 960, 36, "Medium", (255, 255, 255, 245), 320)
    fit_text(d, "sets the edge", 130, 1040, 34, "Medium", (255, 255, 255, 240), 330)
    fit_text(d, "Not in sources", 610, 860, 42, "Bold", (255, 225, 210, 255), 340)
    fit_text(d, "Paper result", 610, 960, 36, "Medium", (255, 255, 255, 245), 320)
    fit_text(d, "not checked", 610, 1040, 34, "Medium", (255, 255, 255, 240), 320)


def draw_close(d):
    arrow(d, (540, 1290), (540, 900), (255, 230, 160, 225), 10, 24)
    fit_text(d, "Sources: NASA / CU Boulder / Exploratorium", 0, 1290, 29,
             "Regular", (220, 235, 255, 245), W, center=True)


def draw_final(d):
    draw_close(d)


DRAW = {"sharp": draw_sharp, "point": draw_point, "many": draw_many,
        "pinhole": draw_pinhole, "split": draw_split, "close": draw_close,
        "final": draw_final}


def draw_scene_image(scene, path):
    idx = {"sharp": 1, "point": 2, "many": 3, "pinhole": 4,
           "split": 5, "close": 6, "final": 7}[scene["kind"]]
    img = ai_background(idx)
    d = ImageDraw.Draw(img, "RGBA")
    DRAW[scene["kind"]](d)
    sp.draw_chrome(d, scene["big"], scene["sub"], scene["src"],
                   scene["captions"], panel="lower")
    img.save(path)


def build():
    audio, starts, duration = sp.make_audio(SCENES, "shadow_sharpness", out_dir=OUT)
    sp.check_duration(duration)
    sp.make_srt(SCENES, starts, duration, OUT / "shadow_sharpness.srt")
    ends = list(starts[1:]) + [duration]
    final_at = starts[5] + 2.0
    assert starts[5] < final_at < duration
    final_card = OUT / "shadow_sharpness_overlay7.png"
    draw_scene_image(FINAL_CARD, final_card)
    entries = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"shadow_sharpness_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        if i + 1 < len(SCENES):
            entries.append((img, ends[i] - starts[i]))
        else:
            entries += [(img, final_at - starts[i]),
                        (final_card, ends[i] - final_at),
                        (final_card, None)]
    sp.write_concat_list(entries, OUT / "shadow_sharpness_list.txt")

    final = OUT / "shadow_sharpness_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0",
        "-i", str(OUT / "shadow_sharpness_list.txt"),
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


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--generate-bg", action="store_true")
    ap.add_argument("--measure", action="store_true")
    args = ap.parse_args()
    if args.generate_bg:
        generate_ai_background()
    elif args.measure:
        _, starts, duration = sp.make_audio(SCENES, "shadow_sharpness", out_dir=OUT)
        print("DURATION", duration)
        print("SCENE_STARTS", starts)
    else:
        build()
