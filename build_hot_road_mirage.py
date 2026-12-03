"""Build the Short: a dry hot road can look wet.

Title: "A Dry Road Can Look Wet #Shorts" (no question mark). Slot: 2026-12-25
21:30 JST. Narration: local Kokoro-82M `af_heart`. Background: frames from one
AI clip generated with FreeVideo (MiniMax H3), low-memory settings; text, arrows
and the can-say / cannot-say panels are overlays on those AI frames. Music:
魔王魂 "Piano 12", not synthetic, mixed low.

Sources opened directly with `read` on 2026-11-29:
  Hong Kong Observatory, "Mirage" (25 May 2020)
      https://www.hko.gov.hk/en/blog/Mirage.html
  Optical Society of America / Florida State University, "Natural Mirage"
      https://osa.magnet.fsu.edu/illusions/naturalmirage.html
  Harvard Natural Sciences Lecture Demonstrations, "Hot Road Mirage"
      https://sciencedemonstrations.fas.harvard.edu/presentations/hot-road-mirage
All are educational pages, not the original research paper. No number from
these pages is used in the script: Harvard's numbers describe a laboratory
roadbed and HKO's describe a separate sea case, so a hook number would imply
an unmeasured road temperature.

Usage:
  python build_hot_road_mirage.py --generate-bg   # one FreeVideo clip + frames
  python build_hot_road_mirage.py --measure       # narration timing only
  python build_hot_road_mirage.py                 # build_final video once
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
AI_BG = ROOT / "assets" / "ai_hot_road_mirage"
W, H, FPS = sp.W, sp.H, sp.FPS

FV_OUTPUT = Path(r"E:\FreeVideo\runtime\ComfyUI\output")
AI_PROMPT = (
    "Wide view down a long empty asphalt road on a very hot sunny day, "
    "distant horizon in the upper third, a thin smooth band of pale blue sky "
    "light shimmering just above the far road surface like an inferior mirage, "
    "dry matte asphalt in the foreground with no water, no puddle, no ripples, "
    "no droplets, no reflections close to the camera, no people, no vehicles, "
    "no text, no logos, cinematic vertical composition"
)
AI_SEED = 20261227
FRAME_TIMES = [0.3, 1.1, 1.9, 2.7, 3.5, 4.3, 5.1]

SCENES = [
    {"narr": "A dry road can look covered in water. The road is dry.",
     "big": "Dry road", "sub": "Looks wet", "src": "Source: Hong Kong Observatory",
     "kind": "dry", "captions": ["Dry road", "Looks wet"]},
    {"narr": "Hong Kong Observatory says the water is an inverted image of the sky above the hot ground.",
     "big": "Not water", "sub": "Inverted sky", "src": "Source: Hong Kong Observatory",
     "kind": "inverted", "captions": ["Not water", "Inverted sky — HKO"]},
    {"narr": "Florida State's optics site says hot air near the road bends light from the sky up toward your eyes.",
     "big": "Light bends up", "sub": "Hot air near road", "src": "Source: FSU Optics",
     "kind": "bend", "captions": ["Light bends up", "Hot air — FSU"]},
    {"narr": "Harvard's hot-road demo shows light bent so much by a temperature gradient that it appears reflected.",
     "big": "Appears reflected", "sub": "Harvard demo", "src": "Source: Harvard",
     "kind": "reflect", "captions": ["Appears reflected", "Harvard demo"]},
    {"narr": "What we can say: that shimmer is displaced skylight.",
     "big": "We can say", "sub": "Displaced skylight", "src": "Sources: HKO / FSU / Harvard",
     "kind": "say", "captions": ["We can say", "Displaced skylight"]},
    {"narr": "What we cannot say: the road's exact temperature. Our checked sources give no field value. A dry road can look wet.",
     "big": "We cannot say", "sub": "Road temperature: not checked", "src": "Evidence limit",
     "kind": "cannot", "captions": ["Not in sources", "Road temperature"]},
]
FINAL_CARD = {
    "big": "Dry road, wet look", "sub": "Not water — displaced sky",
    "src": "Original paper: not checked", "kind": "final",
    "captions": ["Dry road, wet look", "Not water — displaced sky"],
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
        raise RuntimeError(f"FreeVideo generation failed: {status}. "
                           "No substitute background will be used.")
    clip = freevideo.video_of(entry, output_root=FV_OUTPUT)
    if clip is None or not Path(clip).exists():
        raise RuntimeError(f"FreeVideo produced no mp4: {entry.get('outputs')}")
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
    shade = Image.new("RGBA", (W, H), (6, 12, 28, 62))
    return Image.alpha_composite(img, shade)


def draw_dry(d):
    # The opening's wet-looking shimmer is in the AI frame itself. No sun arrow
    # or hand-drawn water lines: those would imply a mechanism not shown here.
    return


def draw_inverted(d):
    points = [(310, 830), (420, 990), (540, 1230), (660, 990), (770, 830)]
    d.line(points, fill=(120, 220, 255, 220), width=10, joint="curve")
    arrow(d, (700, 990), (770, 830), (120, 220, 255, 235), 10, 24)
    fit_text(d, "sky image", 270, 1090, 34, "Regular", (205, 235, 255, 245), 320)
    fit_text(d, "road stays dry", 620, 1320, 32, "Regular", (255, 225, 200, 245), 340)


def draw_bend(d):
    for x in (320, 540, 760):
        arrow(d, (x, 1260), (x + 40, 830), (255, 205, 130, 235), 10, 24)
    fit_text(d, "hot air", 120, 1300, 34, "Regular", (255, 205, 175, 245), 300)
    fit_text(d, "light bends up", 600, 1300, 34, "Regular", (215, 240, 255, 245), 370)


def draw_reflect(d):
    arrow(d, (540, 1300), (540, 830), (255, 225, 150, 240), 14, 28)
    d.line([(380, 1240), (700, 1240)], fill=(220, 240, 255, 170), width=8)
    fit_text(d, "looks reflected", 620, 1000, 34, "Regular", (255, 235, 200, 245), 340)
    fit_text(d, "no water", 140, 1170, 32, "Regular", (210, 230, 250, 245), 260)


def draw_say(d):
    d.rounded_rectangle([100, 820, 980, 1230], radius=28, fill=(10, 60, 90, 220))
    fit_text(d, "We can say", 140, 880, 46, "Bold", (220, 245, 255, 255), 320)
    fit_text(d, "Displaced skylight", 140, 980, 38, "Medium", (255, 255, 255, 245), 400)
    fit_text(d, "Not water", 140, 1080, 34, "Regular", (255, 255, 255, 235), 340)


def draw_cannot(d):
    d.rounded_rectangle([100, 820, 980, 1280], radius=28, fill=(55, 30, 55, 225))
    fit_text(d, "We cannot say", 140, 880, 46, "Bold", (255, 225, 210, 255), 340)
    fit_text(d, "Road temperature", 140, 980, 40, "Medium", (255, 255, 255, 245), 420)
    fit_text(d, "No field value in checked sources", 140, 1080, 30, "Regular", (255, 255, 255, 240), 500)
    fit_text(d, "Dry road, wet look", 140, 1170, 34, "Medium", (255, 225, 200, 245), 420)


def draw_final(d):
    arrow(d, (540, 1300), (540, 830), (255, 225, 150, 225), 10, 24)
    fit_text(d, "Sources: HKO / FSU / Harvard", 180, 1240, 30, "Regular", (220, 235, 255, 245), 720)


DRAW = {"dry": draw_dry, "inverted": draw_inverted, "bend": draw_bend,
        "reflect": draw_reflect, "say": draw_say, "cannot": draw_cannot,
        "final": draw_final}


def draw_scene_image(scene, path):
    idx = {"dry": 1, "inverted": 2, "bend": 3, "reflect": 4,
           "say": 5, "cannot": 6, "final": 7}[scene["kind"]]
    img = ai_background(idx)
    d = ImageDraw.Draw(img, "RGBA")
    DRAW[scene["kind"]](d)
    sp.draw_chrome(d, scene["big"], scene["sub"], scene["src"],
                   scene["captions"], panel="lower")
    img.save(path)


def build():
    audio, starts, duration = sp.make_audio(SCENES, "hot_road_mirage", out_dir=OUT)
    sp.check_duration(duration)
    sp.make_srt(SCENES, starts, duration, OUT / "hot_road_mirage.srt")
    ends = list(starts[1:]) + [duration]
    final_at = starts[5] + 2.0
    assert starts[5] < final_at < duration
    final_card = OUT / "hot_road_mirage_overlay7.png"
    draw_scene_image(FINAL_CARD, final_card)
    entries = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"hot_road_mirage_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        if i + 1 < len(SCENES):
            entries.append((img, ends[i] - starts[i]))
        else:
            entries += [(img, final_at - starts[i]),
                        (final_card, ends[i] - final_at),
                        (final_card, None)]
    sp.write_concat_list(entries, OUT / "hot_road_mirage_list.txt")

    final = OUT / "hot_road_mirage_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0",
        "-i", str(OUT / "hot_road_mirage_list.txt"),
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
        _, starts, duration = sp.make_audio(SCENES, "hot_road_mirage", out_dir=OUT)
        print("DURATION", duration)
        print("SCENE_STARTS", starts)
    else:
        build()
