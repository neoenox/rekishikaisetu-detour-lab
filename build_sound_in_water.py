"""Build the Short: sound travels faster in water than in air.

Narration: local Kokoro-82M ``af_heart``. Background: frames from one
AI-generated FreeVideo / MiniMax H3 underwater clip in
``assets/ai_sound_in_water/``. Heading/source cards, arrows, labels, the
can-say split and two-line keyword captions are overlays on those AI frames;
no vector artwork, hand-drawn scenery, photo, stock image or real footage is
the background. Music: 魔王魂 "Piano 12" at 0.06 volume, not synthetic.

Sources opened directly with ``read`` on 2026-11-30:
  NOAA National Ocean Service, "How far does sound travel in the ocean?"
      https://oceanservice.noaa.gov/facts/sound.html
  UCLA Physics 5B, David Bauer, "Sound Waves"
      https://dbauer.physics.ucla.edu/5b/20-sound-waves/
  Boston University Physics 211, "Sound Waves"
      http://physics.bu.edu/~redner/211-sp06/class-oscillations/class18_sound.html

Script: out_en/sound_in_water_script.md
Target slot: 2027-01-13 21:30 JST. This build does not upload or schedule.

Optional background generation (run once, before build):
  PYTHONPATH=E:\\yt-shorts-kit python build_sound_in_water.py --generate-bg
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
AI_BG = ROOT / "assets" / "ai_sound_in_water"
FV_OUTPUT = Path(r"E:\FreeVideo\runtime\ComfyUI\output")
W, H, FPS = sp.W, sp.H, sp.FPS
SPEED = 0.96
FRAME_TIMES = [0.2, 0.7, 1.2, 1.7, 2.2, 2.7, 3.2]
# Smallest one-pass profile: 320x576, 4 s, 4 steps.
AI_SEED = 20261201
AI_PROMPT = (
    "vertical 9:16 cinematic underwater scene, clear deep blue water, soft shafts "
    "of light from the surface, gentle drifting particles and very faint concentric "
    "ripple rings in the water, calm still camera, no fish, no people, no text, "
    "no letters, no watermark, no logos, no buildings"
)
# Checked, already AI-generated underwater clip; used only if generation fails.
FALLBACK_CLIP = ROOT / "assets" / "ocean2500" / "deep" / "clip1.mp4"

SCENES = [
    {"narr": "Sound is faster in water, not slower; a University of California page says about four times that of air.",
     "big": "Water: ~4x faster", "sub": "About 4x — UCLA Physics 5B",
     "src": "Source: University of California, Los Angeles",
     "kind": "hook", "captions": ["Water: ~4x faster", "Air: slower"]},
    {"narr": "Its table lists one thousand four hundred eighty meters per second in water, three hundred forty three in air.",
     "big": "1480 vs 343", "sub": "Meters per second, at 20°C — UCLA",
     "src": "Source: UCLA Physics 5B",
     "kind": "table", "captions": ["Water: 1480 m/s", "Air: 343 m/s"]},
    {"narr": "NOAA says sound moves much faster in water, and its sound channel carries waves thousands of miles.",
     "big": "NOAA", "sub": "Faster in water; channel carries sound",
     "src": "Source: NOAA Ocean Service",
     "kind": "noaa", "captions": ["NOAA: faster in water", "Channel: thousands of miles"]},
    {"narr": "Boston University says liquids have higher bulk modulus, so they resist compression and carry sound faster.",
     "big": "Bulk modulus", "sub": "Liquids resist compression",
     "src": "Source: Boston University Physics",
     "kind": "bu", "captions": ["Liquids: higher bulk modulus", "Harder to compress"]},
    {"narr": "So underwater, the air is not the fast lane.",
     "big": "Water is faster", "sub": "Water wins",
     "src": "Source: UCLA / NOAA / Boston U.",
     "kind": "lane", "captions": ["Water is faster", "Air: slower"]},
    {"narr": "We can say water is faster. One fixed speed is not in sources. We did not check the original paper.",
     "big": "What we can say", "sub": "Original paper: not checked",
     "src": "Sources: UCLA / NOAA / Boston U.",
     "kind": "split", "captions": ["Water is faster", "One fixed speed: not in sources"]},
]
FINAL_CARD = dict(SCENES[-1], big="Water is faster",
                  sub="Original paper: not checked",
                  src="Sources: UCLA / NOAA / Boston U.")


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
    """Two speed arrows: the water arrow is roughly four times the air arrow."""
    arrow(d, (150, 700), (330, 700), (255, 220, 150, 235), 14, 26)
    arrow(d, (150, 880), (870, 880), (140, 220, 255, 245), 14, 26)
    fit_text(d, "air", 150, 620, 38, "Medium", (255, 235, 190, 245), 180)
    fit_text(d, "water", 150, 800, 38, "Medium", (205, 240, 255, 245), 220)
    d.rounded_rectangle([650, 600, 980, 740], radius=24, fill=(3, 30, 62, 225))
    fit_text(d, "about 4x", 680, 630, 48, "Bold", (255, 255, 255, 255), 270, center=True)


def draw_table(d):
    d.rounded_rectangle([90, 800, 500, 1140], radius=28, fill=(8, 52, 92, 230))
    d.rounded_rectangle([580, 800, 990, 1140], radius=28, fill=(58, 40, 64, 230))
    fit_text(d, "water", 110, 830, 42, "Bold", (205, 240, 255, 255), 370, center=True)
    fit_text(d, "1480 m/s", 110, 930, 56, "Bold", (255, 255, 255, 255), 370, center=True)
    fit_text(d, "air", 600, 830, 42, "Bold", (255, 225, 190, 255), 370, center=True)
    fit_text(d, "343 m/s", 600, 930, 56, "Bold", (255, 255, 255, 255), 370, center=True)
    arrow(d, (520, 1030), (565, 1030), (255, 215, 145, 235), 10, 20)


def draw_noaa(d):
    d.rounded_rectangle([100, 790, 980, 1190], radius=28, fill=(6, 44, 82, 220))
    arrow(d, (230, 870), (230, 1030), (150, 220, 255, 235), 12, 24)
    arrow(d, (850, 1130), (850, 970), (150, 220, 255, 235), 12, 24)
    d.line([(230, 1030), (430, 1100), (650, 1000), (850, 970)],
           fill=(255, 215, 140, 235), width=10)
    fit_text(d, "sound channel", 330, 820, 44, "Bold", (255, 255, 255, 255), 420, center=True)
    fit_text(d, "thousands of miles", 310, 1130, 36, "Medium", (215, 240, 255, 245), 470, center=True)


def draw_bu(d):
    d.rounded_rectangle([100, 810, 470, 1160], radius=28, fill=(62, 38, 62, 225))
    d.rounded_rectangle([620, 810, 990, 1160], radius=28, fill=(8, 54, 92, 225))
    fit_text(d, "gas", 120, 850, 44, "Bold", (255, 225, 195, 255), 330, center=True)
    fit_text(d, "liquid", 640, 850, 44, "Bold", (205, 240, 255, 255), 330, center=True)
    for i in range(3):
        d.line([(190 + i * 70, 1010), (220 + i * 70, 920)],
               fill=(255, 225, 195, 220), width=8)
    for i in range(3):
        d.line([(710 + i * 70, 1010), (740 + i * 70, 900)],
               fill=(150, 220, 255, 235), width=8)
    arrow(d, (490, 990), (595, 990), (255, 215, 140, 235), 12, 24)
    fit_text(d, "bulk modulus up", 250, 1080, 34, "Medium", (220, 240, 255, 245), 620, center=True)


def draw_lane(d):
    d.rounded_rectangle([120, 800, 960, 1130], radius=28, fill=(5, 36, 72, 225))
    fit_text(d, "air", 180, 850, 42, "Medium", (255, 225, 190, 245), 230, center=True)
    fit_text(d, "water", 640, 850, 42, "Medium", (205, 240, 255, 245), 230, center=True)
    arrow(d, (300, 990), (410, 990), (255, 225, 190, 220), 10, 20)
    arrow(d, (670, 990), (890, 990), (140, 220, 255, 245), 12, 24)
    fit_text(d, "fast lane", 370, 1060, 34, "Regular", (255, 255, 255, 245), 340, center=True)


def draw_split(d):
    d.rounded_rectangle([90, 790, 500, 1210], radius=28, fill=(10, 60, 90, 230))
    d.rounded_rectangle([580, 790, 990, 1210], radius=28, fill=(56, 30, 55, 230))
    fit_text(d, "We can say", 120, 850, 46, "Bold", (220, 245, 255, 255), 350)
    fit_text(d, "water is", 120, 950, 38, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "faster", 120, 1030, 38, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "Not in sources", 610, 850, 44, "Bold", (255, 225, 210, 255), 350)
    fit_text(d, "one fixed speed", 610, 950, 34, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "for all depths", 610, 1030, 34, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "Original paper: not checked", 130, 1250, 32, "Regular",
             (255, 235, 210, 245), 830, center=True)


def draw_finalcard(d):
    arrow(d, (180, 790), (360, 790), (255, 220, 150, 235), 14, 26)
    arrow(d, (180, 970), (900, 970), (140, 220, 255, 245), 14, 26)
    fit_text(d, "air", 180, 710, 38, "Medium", (255, 235, 190, 245), 180)
    fit_text(d, "water", 180, 890, 38, "Medium", (205, 240, 255, 245), 220)


DRAW = {"hook": draw_hook, "table": draw_table, "noaa": draw_noaa,
        "bu": draw_bu, "lane": draw_lane, "split": draw_split,
        "finalcard": draw_finalcard}


def draw_scene_image(scene, path):
    idx = {"hook": 1, "table": 2, "noaa": 3, "bu": 4,
           "lane": 5, "split": 6, "finalcard": 7}
    kind = scene["kind"]
    img = ai_background(idx[kind])
    d = ImageDraw.Draw(img, "RGBA")
    DRAW[kind](d)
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
    """Only a checked AI-generated underwater clip may substitute on failure."""
    if not FALLBACK_CLIP.exists():
        raise RuntimeError(f"generation failed ({reason}) and fallback clip is missing")
    dest = AI_BG / "sound_in_water_reused_clip.mp4"
    shutil.copyfile(FALLBACK_CLIP, dest)
    extract_frames(dest)
    print("DEVIATION", "AI generation failed; reused checked AI underwater clip", reason)
    print("BACKGROUND_REUSED", dest)


def generate_background():
    """Queue one low-memory FreeVideo job; reuse a checked AI clip on failure."""
    sp.ensure_ytkit()
    from ytkit import freevideo
    AI_BG.mkdir(parents=True, exist_ok=True)
    running, pending = freevideo.queue_state()
    print("QUEUE_BEFORE", running, pending)
    if running or pending:
        reuse_checked_clip(f"queue busy: {running} running, {pending} pending")
        return
    try:
        graph = freevideo.graph(AI_PROMPT, 320, 576, 4.0, seed=AI_SEED,
                                quality="fastest", base_steps=4)
        response = freevideo.post("/prompt", {"prompt": graph}, timeout=90)
        pid = response.get("prompt_id")
        if not pid:
            raise RuntimeError(f"no prompt id: {response}")
        print("PROMPT_ID", pid)
        entry, status = freevideo.wait(pid, limit=1800, poll=15)
        if entry is None:
            raise RuntimeError(f"generation failed: {status}")
        clip = freevideo.video_of(entry, output_root=FV_OUTPUT)
        if clip is None or not Path(clip).exists():
            raise RuntimeError(f"no mp4 produced: status={status}, outputs={entry.get('outputs')}")
        dest = AI_BG / "sound_in_water_clip.mp4"
        shutil.copyfile(clip, dest)
        extract_frames(dest)
        print("BACKGROUND_NEW", dest)
        print("STATUS", status)
    except Exception as exc:
        reuse_checked_clip(str(exc))


def build(force=False):
    audio, starts, duration = sp.make_audio(
        SCENES, "sound_in_water", out_dir=OUT, force=force, speed=SPEED)
    sp.make_srt(SCENES, starts, duration, OUT / "sound_in_water.srt")
    ends = list(starts[1:]) + [duration]
    scene_lengths = sp.check_scene_lengths(starts, duration)
    sp.check_duration(duration)
    final_at = ends[-1] - 3.0
    if not starts[-1] < final_at < duration:
        raise RuntimeError("final card does not fit inside the closing scene")
    final_card = OUT / "sound_in_water_overlay7.png"
    draw_scene_image(dict(FINAL_CARD, kind="finalcard"), final_card)
    entries = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"sound_in_water_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        if i + 1 < len(SCENES):
            entries.append((img, ends[i] - starts[i]))
        else:
            entries += [(img, final_at - starts[i]),
                        (final_card, ends[i] - final_at),
                        (final_card, None)]
    sp.write_concat_list(entries, OUT / "sound_in_water_list.txt")

    final = OUT / "sound_in_water_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "sound_in_water_list.txt"),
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
    else:
        build(force="--force-audio" in sys.argv)
