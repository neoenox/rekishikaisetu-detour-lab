"""Build the Short: fog is a cloud at ground level.

Title: "Fog Is a Cloud You Can Walk Through #Shorts" (no question mark). Slot:
2026-01-01 21:30 JST. Narration: local Kokoro-82M `af_heart`. Background:
frames from one purpose-made AI fog clip generated with FreeVideo (MiniMax
H3) at low-memory settings; heading/source cards, arrows, label panels and
two-line keyword captions are overlays on those AI frames. Music:
魔王魂 "Piano 12", not synthetic, mixed low.

Sources opened directly with `read` on 2026-11-29:
  NOAA NESDIS, "What's the Difference Between Fog and Clouds?" (2 Sep 2025)
      https://www.nesdis.noaa.gov/about/k-12-education/atmosphere/whats-the-difference-between-fog-and-clouds
  NOAA / National Weather Service, JetStream "Types of Weather Phenomena"
      https://www.noaa.gov/jetstream/synoptic/types-of-weather-phenomena
  NOAA / National Weather Service, JetStream "Weather Glossary: F's"
      https://www.noaa.gov/jetstream/appendix/weather-glossary-f
  NASA Earthdata, "Fog"
      https://www.earthdata.nasa.gov/topics/atmosphere/fog
All are official first-party agency pages, not the original research paper.
We did not check the original paper. The one-kilometre hook number is quoted
from the checked NOAA/NWS pages, not invented or calculated.

Usage:
  python build_fog_cloud.py --generate-bg   # one FreeVideo clip + frames
  python build_fog_cloud.py --measure       # narration timing only
  python build_fog_cloud.py                 # build final video once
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
AI_BG = ROOT / "assets" / "ai_fog_cloud"
W, H, FPS = sp.W, sp.H, sp.FPS

FV_OUTPUT = Path(r"E:\FreeVideo\runtime\ComfyUI\output")
AI_PROMPT = (
    "Vertical 9:16 cinematic view along a quiet forest path on a cool morning, "
    "thick soft white fog hugging the ground between tall trees, low cloud "
    "layer sitting at ground level, visibility fading into pale grey in the "
    "distance, damp grass, soft diffused daylight, calm still air, "
    "no people, no animals, no text, no logos, no rain, no smoke"
)
AI_SEED = 20261229
FRAME_TIMES = [0.3, 1.1, 1.9, 2.7, 3.5, 4.3, 5.1]

SCENES = [
    {"narr": "Fog is a cloud you can walk through. NOAA's fog line: under one kilometre of visibility.",
     "big": "Ground-level cloud", "sub": "Under 1 km — NOAA/NWS",
     "src": "Source: NOAA/NWS JetStream", "kind": "walk",
     "captions": ["Ground-level cloud", "Under 1 km — NOAA/NWS"]},
    {"narr": "NOAA's satellite service says fog is a kind of cloud that touches the ground.",
     "big": "Cloud touches ground", "sub": "NOAA NESDIS",
     "src": "Source: NOAA NESDIS", "kind": "touch",
     "captions": ["Cloud touches ground", "NOAA NESDIS"]},
    {"narr": "NASA Earthdata describes fog as ground-level clouds of tiny water droplets.",
     "big": "Ground-level clouds", "sub": "Tiny droplets — NASA",
     "src": "Source: NASA Earthdata", "kind": "droplets",
     "captions": ["Ground-level clouds", "Tiny droplets — NASA"]},
    {"narr": "NOAA's National Weather Service says fog stays suspended; unlike drizzle, it does not fall.",
     "big": "Does not fall", "sub": "Unlike drizzle — NWS",
     "src": "Source: NOAA/NWS JetStream", "kind": "suspended",
     "captions": ["Does not fall", "Unlike drizzle — NWS"]},
    {"narr": "What we can say: a ground-level cloud under one kilometre, made of droplets.",
     "big": "We can say", "sub": "Ground-level cloud",
     "src": "Sources: NOAA / NASA", "kind": "say",
     "captions": ["We can say", "Ground-level cloud"]},
    {"narr": "What we cannot say: the original paper's definition. We did not check it. A cloud you can walk through.",
     "big": "We cannot say", "sub": "Original paper: not checked",
     "src": "Evidence limit", "kind": "cannot",
     "captions": ["Not in sources", "Original paper"]},
]
FINAL_CARD = {
    "big": "Fog is a cloud", "sub": "You can walk through",
    "src": "Original paper: not checked", "kind": "final",
    "captions": ["A cloud you can", "walk through"],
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


def draw_walk(d):
    # The fog itself is in the AI frame. No hand-drawn fog: only a label.
    fit_text(d, "inside the cloud", 0, 1270, 36, "Regular",
             (225, 240, 255, 245), W, center=True)


def draw_touch(d):
    arrow(d, (540, 900), (540, 1300), (230, 245, 255, 235), 12, 28)
    fit_text(d, "cloud base", 610, 900, 34, "Regular", (225, 240, 255, 245), 300)
    fit_text(d, "ground", 610, 1220, 34, "Regular", (255, 225, 200, 245), 260)


def draw_droplets(d):
    for x, y in ((360, 1000), (530, 1100), (720, 980)):
        d.ellipse([x - 9, y - 9, x + 9, y + 9], outline=(200, 235, 255, 230), width=5)
    arrow(d, (780, 1180), (600, 1070), (200, 235, 255, 235), 9, 22)
    fit_text(d, "tiny droplets", 150, 1240, 34, "Regular", (215, 240, 255, 245), 360)


def draw_suspended(d):
    arrow(d, (540, 1330), (540, 940), (255, 225, 150, 240), 12, 26)
    d.line([(320, 1350), (760, 1350)], fill=(255, 225, 200, 180), width=8)
    fit_text(d, "stays up", 620, 1010, 34, "Regular", (255, 235, 200, 245), 300)
    fit_text(d, "not falling", 110, 1370, 32, "Regular", (220, 235, 255, 245), 320)


def draw_say(d):
    d.rounded_rectangle([100, 820, 980, 1230], radius=28, fill=(10, 60, 90, 220))
    fit_text(d, "We can say", 140, 880, 46, "Bold", (220, 245, 255, 255), 340)
    fit_text(d, "Ground-level cloud", 140, 980, 38, "Medium", (255, 255, 255, 245), 560)
    fit_text(d, "Under 1 km, droplets", 140, 1080, 32, "Regular", (255, 255, 255, 235), 520)


def draw_cannot(d):
    d.rounded_rectangle([100, 800, 980, 1290], radius=28, fill=(55, 30, 55, 225))
    fit_text(d, "We cannot say", 140, 850, 46, "Bold", (255, 225, 210, 255), 360)
    fit_text(d, "Original paper", 140, 950, 40, "Medium", (255, 255, 255, 245), 460)
    fit_text(d, "Not checked", 140, 1040, 36, "Medium", (255, 255, 255, 240), 360)
    fit_text(d, "Not in checked sources", 140, 1130, 30, "Regular", (255, 255, 255, 235), 520)


def draw_final(d):
    arrow(d, (540, 1300), (540, 830), (230, 245, 255, 225), 10, 24)
    fit_text(d, "Sources: NOAA NESDIS / NOAA NWS / NASA", 0, 1240, 29,
             "Regular", (220, 235, 255, 245), W, center=True)


DRAW = {"walk": draw_walk, "touch": draw_touch, "droplets": draw_droplets,
        "suspended": draw_suspended, "say": draw_say, "cannot": draw_cannot,
        "final": draw_final}


def draw_scene_image(scene, path):
    idx = {"walk": 1, "touch": 2, "droplets": 3, "suspended": 4,
           "say": 5, "cannot": 6, "final": 7}[scene["kind"]]
    img = ai_background(idx)
    d = ImageDraw.Draw(img, "RGBA")
    DRAW[scene["kind"]](d)
    sp.draw_chrome(d, scene["big"], scene["sub"], scene["src"],
                   scene["captions"], panel="lower")
    img.save(path)


def make_reviewed_audio():
    """Re-synth only the corrected scene; keep the previous scene starts."""
    for i, scene in enumerate(SCENES, 1):
        wav = OUT / f"fog_cloud_scene{i}.wav"
        if i == 2:  # only scene 2 wording changed after review
            sp.synth_scene(scene["narr"], wav)
        if i in (1, 2):  # scene 1 had the reported silent opening
            sp.trim_leading_silence(wav)
    wavs = [OUT / f"fog_cloud_scene{i}.wav" for i in range(1, len(SCENES) + 1)]
    return sp.assemble_audio(wavs, "fog_cloud", out_dir=OUT, preserve=True)


def build():
    audio, starts, duration = make_reviewed_audio()
    sp.check_duration(duration)
    sp.make_srt(SCENES, starts, duration, OUT / "fog_cloud.srt")
    ends = list(starts[1:]) + [duration]
    final_at = starts[5] + 2.0
    assert starts[5] < final_at < duration
    final_card = OUT / "fog_cloud_overlay7.png"
    draw_scene_image(FINAL_CARD, final_card)
    entries = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"fog_cloud_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        if i + 1 < len(SCENES):
            entries.append((img, ends[i] - starts[i]))
        else:
            entries += [(img, final_at - starts[i]),
                        (final_card, ends[i] - final_at),
                        (final_card, None)]
    sp.write_concat_list(entries, OUT / "fog_cloud_list.txt")

    final = OUT / "fog_cloud_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0",
        "-i", str(OUT / "fog_cloud_list.txt"),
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
        _, starts, duration = make_reviewed_audio()
        print("DURATION", duration)
        print("SCENE_STARTS", starts)
    else:
        build()
