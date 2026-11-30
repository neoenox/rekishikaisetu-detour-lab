"""Build the Short: dew forms when a cool surface brings air to its dew point.

Narration: local Kokoro-82M ``af_heart``. Background: seven frames from one
AI-generated FreeVideo / MiniMax H3 dew-on-grass clip in ``assets/ai_dew_point/``.
Heading/source cards, arrows, labels, the can-say split and two-line keyword
captions are overlays on those AI frames; no vector artwork, hand-drawn scenery,
photo, stock image or real footage is the background. Music: 魔王魂 "Piano 12"
at 0.06 volume, not synthetic.

Sources opened directly with ``read`` on 2026-11-30:
  NOAA / National Weather Service, Central Illinois, "Severe Weather Topics,
    Week 3: What is Dewpoint?"
      https://www.weather.gov/ilx/swop-springtopics3
  NOAA / National Weather Service, La Crosse, "Dew Point vs Humidity"
      https://www.weather.gov/arx/why_dewpoint_vs_humidity
  UCAR Center for Science Education, "Humidity"
      https://scied.ucar.edu/learning-zone/how-weather-works/humidity
  NOAA / National Weather Service glossary, "Dew" (corroboration only)
      https://forecast.weather.gov/glossary.php?word=DEW

Script: out_en/dew_point_script.md
Target slot: 2027-01-11 21:30 JST. This build does not upload or schedule.

Optional commands (run in this order):
  PYTHONPATH=E:\\yt-shorts-kit python build_dew_point.py --generate-bg
  PYTHONPATH=E:\\yt-shorts-kit python build_dew_point.py --audio-check
  PYTHONPATH=E:\\yt-shorts-kit python build_dew_point.py
"""
import json
import shutil
import subprocess
import sys
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from detour_ffmpeg import ffmpeg as _ffmpeg
FFMPEG = _ffmpeg()

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_dew_point"
FV_OUTPUT = Path(r"E:\FreeVideo\runtime\ComfyUI\output")
W, H, FPS = 1080, 1920, 24

MODEL = ROOT / "assets" / "tts" / "kokoro" / "kokoro-v1.0.int8.onnx"
VOICES = ROOT / "assets" / "tts" / "kokoro" / "voices-v1.0.bin"
VOICE_NAME = "af_heart"
LANG = "en-us"
SPEED = 0.90
FRAME_TIMES = [0.2, 0.7, 1.2, 1.7, 2.2, 2.7, 3.2]
# One low-memory one-pass FreeVideo profile only: 320x576, 4 s, 4 steps.
AI_SEED = 20270112
AI_PROMPT = (
    "vertical 9:16 cinematic extreme close-up of dew droplets on green grass "
    "blades at dawn, many tiny clear water beads clinging to cool green blades, "
    "shallow depth of field, soft cool morning light, blurred green background, "
    "calm still camera, no people, no animals, no text, no letters, no watermark, "
    "no logos, no rain, no forest path, no fog"
)

SCENES = [
    {"narr": "Grass does not leak water. Dew comes from air. National Weather Service: air at fifteen degrees Celsius cools to five.",
     "big": "Not leaking water", "sub": "Air 15°C → 5°C — NWS",
     "src": "Source: NWS Central Illinois", "kind": "hook",
     "captions": ["Not leaking water", "Air 15°C → 5°C"]},
    {"narr": "National Weather Service says saturation turns vapor into droplets on cool grass.",
     "big": "Vapor to droplets", "sub": "Saturation — NWS",
     "src": "Source: National Weather Service", "kind": "vapor",
     "captions": ["Vapor → droplets", "Cool grass"]},
    {"narr": "The National Weather Service defines dew point as the temperature for one hundred percent relative humidity.",
     "big": "Dew point", "sub": "100% relative humidity — NWS",
     "src": "Source: NWS La Crosse", "kind": "rh",
     "captions": ["Dew point", "100% relative humidity"]},
    {"narr": "University Corporation for Atmospheric Research says dew on grass comes from vapor, like water on a cool mirror.",
     "big": "Drops from vapor", "sub": "Cool mirror — UCAR",
     "src": "Source: UCAR", "kind": "mirror",
     "captions": ["Drops from vapor", "Cool mirror"]},
    {"narr": "We can say cooled air makes dew. Leaking is not in sources. We did not check the original paper.",
     "big": "What we can say", "sub": "What is not in sources",
     "src": "Original paper: not checked", "kind": "split",
     "captions": ["Cooled air → dew", "Leaking: not in sources"]},
    {"narr": "Dew comes from air. Grass just gets cold.",
     "big": "Dew from air", "sub": "Grass gets cold",
     "src": "Source: NWS / UCAR", "kind": "final",
     "captions": ["Dew from air", "Grass gets cold"]},
]
FINAL_CARD = dict(SCENES[-1], sub="Original paper: not checked",
                  src="Source: NWS / UCAR")


def font(size, variation):
    f = ImageFont.truetype("C:/Windows/Fonts/NotoSansJP-VF.ttf", size)
    f.set_variation_by_name(variation)
    return f


def fit_text(d, text, x, y, size, variation, fill, max_w, center=False, stroke=0):
    while size > 24:
        f = font(size, variation)
        if d.textbbox((0, 0), text, font=f)[2] <= max_w:
            break
        size -= 2
    f = font(size, variation)
    xx = x + (max_w - d.textbbox((0, 0), text, font=f)[2]) // 2 if center else x
    d.text((xx, y), text, font=f, fill=fill,
           stroke_width=stroke, stroke_fill=(2, 18, 45, 255))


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


def arrow(d, p1, p2, color, width=12, head=26):
    d.line([p1, p2], fill=color, width=width)
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    length = max(1.0, (dx * dx + dy * dy) ** 0.5)
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    for s in (-1, 1):
        q = (p2[0] - ux * head + s * px * head * 0.55,
             p2[1] - uy * head + s * py * head * 0.55)
        d.line([p2, q], fill=color, width=width)


def droplet(d, x, y, r=10, color=(230, 248, 255, 245)):
    """Annotation marker over a droplet in the AI frame, not a background."""
    d.ellipse([x - r, y - r, x + r, y + r], outline=color, width=5)
    d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=color)


def vapor_dots(d, xs, y, color=(190, 225, 255, 220)):
    for i, x in enumerate(xs):
        yy = y + (i % 2) * 24
        d.ellipse([x - 6, yy - 6, x + 6, yy + 6], outline=color, width=4)


def draw_hook(d):
    droplet(d, 165, 545, 13)
    d.rounded_rectangle([90, 700, 470, 840], radius=24, fill=(5, 30, 60, 225))
    fit_text(d, "air 15°C", 110, 730, 44, "Bold", (255, 240, 190, 255), 340, center=True)
    arrow(d, (300, 700), (240, 585), (255, 220, 140, 235), 12, 26)
    d.rounded_rectangle([585, 700, 990, 840], radius=24, fill=(12, 48, 92, 225))
    fit_text(d, "cools to 5°C", 605, 730, 44, "Bold", (215, 240, 255, 255), 360, center=True)
    arrow(d, (765, 700), (215, 585), (150, 215, 255, 235), 10, 24)
    fit_text(d, "not leaking", 700, 600, 34, "Regular", (210, 235, 255, 245), 260, center=True)


def draw_vapor(d):
    vapor_dots(d, [150, 260, 370], 790)
    fit_text(d, "vapor", 190, 855, 34, "Regular", (190, 230, 255, 245), 240, center=True)
    arrow(d, (420, 800), (620, 670), (255, 220, 140, 235), 12, 26)
    droplet(d, 720, 610, 12)
    fit_text(d, "liquid drops", 620, 490, 38, "Medium", (255, 245, 210, 250), 360, center=True)


def draw_rh(d):
    droplet(d, 185, 560, 12)
    d.rounded_rectangle([515, 730, 990, 930], radius=28, fill=(8, 40, 80, 230))
    fit_text(d, "100%", 545, 755, 66, "Bold", (255, 245, 200, 255), 410, center=True)
    fit_text(d, "relative humidity", 535, 850, 36, "Medium", (215, 240, 255, 250), 430, center=True)
    arrow(d, (750, 730), (230, 600), (150, 215, 255, 235), 11, 26)


def draw_mirror(d):
    d.rounded_rectangle([90, 760, 500, 1140], radius=28, fill=(10, 55, 85, 225))
    d.rounded_rectangle([580, 760, 990, 1140], radius=28, fill=(22, 42, 82, 225))
    fit_text(d, "grass", 110, 800, 46, "Bold", (220, 245, 255, 255), 360, center=True)
    fit_text(d, "cool mirror", 600, 800, 44, "Bold", (225, 235, 255, 255), 360, center=True)
    droplet(d, 295, 970, 13)
    droplet(d, 785, 970, 13)
    fit_text(d, "from vapor", 110, 1060, 36, "Medium", (255, 245, 205, 250), 360, center=True)
    fit_text(d, "from vapor", 600, 1060, 36, "Medium", (255, 245, 205, 250), 360, center=True)
    arrow(d, (500, 950), (580, 950), (255, 210, 130, 235), 10, 22)


def draw_split(d):
    d.rounded_rectangle([90, 760, 500, 1200], radius=28, fill=(10, 60, 90, 225))
    d.rounded_rectangle([580, 760, 990, 1200], radius=28, fill=(55, 30, 55, 225))
    fit_text(d, "We can say", 120, 820, 46, "Bold", (220, 245, 255, 255), 350)
    fit_text(d, "cooled air", 120, 920, 38, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "makes dew", 120, 1000, 38, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "Not in sources", 610, 820, 44, "Bold", (255, 225, 210, 255), 350)
    fit_text(d, "grass leaking", 610, 920, 36, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "water", 610, 1000, 36, "Medium", (255, 255, 255, 245), 350)


def draw_final(d):
    vapor_dots(d, [150, 235, 320], 770)
    arrow(d, (360, 780), (600, 630), (255, 220, 140, 235), 12, 26)
    droplet(d, 720, 570, 12)
    fit_text(d, "air → dew", 600, 450, 38, "Medium", (200, 235, 255, 245), 350, center=True)


DRAW = {"hook": draw_hook, "vapor": draw_vapor, "rh": draw_rh, "mirror": draw_mirror,
        "split": draw_split, "final": draw_final}


def draw_scene_image(scene, path):
    idx = {"hook": 1, "vapor": 2, "rh": 3, "mirror": 4,
           "split": 5, "final": 6, "finalcard": 7}
    kind = scene["kind"]
    img = ai_background(7 if kind == "finalcard" else idx[kind])
    d = ImageDraw.Draw(img, "RGBA")
    DRAW["final" if kind == "finalcard" else kind](d)
    d.rounded_rectangle([70, 110, W - 70, 430], radius=36, fill=(2, 18, 45, 210))
    fit_text(d, scene["big"], 110, 150, 76, "Bold", (255, 255, 255, 255), 880, stroke=3)
    fit_text(d, scene["sub"], 110, 270, 40, "Regular", (205, 230, 255, 255), 880, stroke=3)
    fit_text(d, scene["src"], 110, 348, 32, "Regular", (160, 200, 240, 255), 880, stroke=3)
    d.rectangle([0, 1400, W, 1660], fill=(0, 10, 30, 220))
    y = 1440
    for line in scene["captions"][:2]:
        fit_text(d, line, 0, y, 54, "Medium", (255, 255, 255, 255), 1000, center=True, stroke=3)
        y += 72
    d.text((70, 1875), "THE DETOUR LAB", font=font(32, "Regular"),
           fill=(255, 255, 255, 255))
    img.save(path)


def wav_duration(path):
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / w.getframerate()


def synth_scene(text, wav_path):
    import soundfile as sf
    from kokoro_onnx import Kokoro
    samples, sr = Kokoro(str(MODEL), str(VOICES)).create(
        text, voice=VOICE_NAME, lang=LANG, speed=SPEED
    )
    sf.write(str(wav_path), samples, sr, subtype="PCM_16")


def make_audio():
    wavs = []
    for i, scene in enumerate(SCENES, 1):
        wav = OUT / f"dew_point_scene{i}.wav"
        if not wav.exists():
            synth_scene(scene["narr"], wav)
        wavs.append(wav)
    frames, starts = [], []
    acc = 0.0
    for i, p in enumerate(wavs):
        with wave.open(str(p), "rb") as w:
            rate = w.getframerate()
            dur = w.getnframes() / rate
            frames.append(w.readframes(w.getnframes()))
        starts.append(acc)
        acc += dur
        if i < len(wavs) - 1:
            frames.append(b"\x00\x00" * int(rate * 0.2))
            acc += 0.2
    frames.append(b"\x00\x00" * int(rate * 1.0))
    audio = OUT / "dew_point_narration.wav"
    with wave.open(str(audio), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(frames))
    with wave.open(str(audio), "rb") as wf:
        duration = wf.getnframes() / wf.getframerate()
    (OUT / "dew_point_scene_starts.json").write_text(
        json.dumps({"scene_starts": starts, "audio_duration": duration}), encoding="utf8"
    )
    return audio, starts, duration


def stamp(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def make_srt(starts, duration):
    ends = [starts[i + 1] - 0.1 for i in range(len(starts) - 1)] + [duration - 0.1]
    lines = []
    for i, scene in enumerate(SCENES):
        lines += [str(i + 1), f"{stamp(starts[i])} --> {stamp(ends[i])}", scene["narr"], ""]
    (OUT / "dew_point.srt").write_text("\n".join(lines), encoding="utf8")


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
    """Queue exactly one low-memory FreeVideo dew-on-grass clip; no fallback."""
    sys.path.insert(0, r"E:\yt-shorts-kit")
    from ytkit import freevideo
    AI_BG.mkdir(parents=True, exist_ok=True)
    # Remove old fog-derived assets so a failure cannot silently reuse them.
    old_assets = [AI_BG / "dew_point_clip.mp4", AI_BG / "generation_record.json"]
    old_assets += [AI_BG / f"bg{i}.png" for i in range(1, 8)]
    for old in old_assets:
        if old.exists():
            old.unlink()
    record = {"date": "2026-11-30", "prompt": AI_PROMPT, "seed": AI_SEED,
              "profile": "320x576, 4.0 s, one pass, quality=fastest, base_steps=4",
              "queue_before": None, "prompt_id": None, "status": None,
              "clip": None, "error": None}
    running, pending = freevideo.queue_state()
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
        message = f"FreeVideo generation failed: {status}; no fallback will be used"
        record["error"] = message
        (AI_BG / "generation_record.json").write_text(json.dumps(record, indent=2), encoding="utf8")
        raise RuntimeError(message)
    clip = freevideo.video_of(entry, output_root=FV_OUTPUT)
    if clip is None or not Path(clip).exists():
        message = f"FreeVideo produced no mp4: status={status}, outputs={entry.get('outputs')}"
        record["error"] = message
        (AI_BG / "generation_record.json").write_text(json.dumps(record, indent=2), encoding="utf8")
        raise RuntimeError(message)
    dest = AI_BG / "dew_point_clip.mp4"
    shutil.copyfile(clip, dest)
    extract_frames(dest)
    record["clip"] = str(dest)
    (AI_BG / "generation_record.json").write_text(json.dumps(record, indent=2), encoding="utf8")
    print("BACKGROUND_NEW", dest, "from", clip)
    print("GENERATION_RECORD", record)


def build():
    audio, starts, duration = make_audio()
    make_srt(starts, duration)
    ends = list(starts[1:]) + [duration]
    scene_lengths = [ends[i] - starts[i] for i in range(len(SCENES))]
    for i, length in enumerate(scene_lengths, 1):
        if not 3 <= length <= 9:
            raise RuntimeError(f"scene {i} length {length:.3f}s outside 3-9s")
    final_at = starts[5] + 1.8
    assert starts[5] < final_at < duration
    final_card = OUT / "dew_point_overlay7.png"
    draw_scene_image(dict(FINAL_CARD, kind="finalcard"), final_card)
    lines = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"dew_point_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        if i + 1 < len(SCENES):
            lines += [f"file '{img}'", f"duration {ends[i] - starts[i]:.3f}"]
        else:
            lines += [f"file '{img}'", f"duration {final_at - starts[i]:.3f}",
                      f"file '{final_card}'", f"duration {ends[i] - final_at:.3f}"]
    lines.append(f"file '{final_card}'")
    (OUT / "dew_point_list.txt").write_text("\n".join(lines), encoding="utf8")

    bgm = ROOT / "assets" / "bgm_maou" / "maou_bgm_piano12.mp3"
    final = OUT / "dew_point_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "dew_point_list.txt"),
        "-i", str(audio), "-i", str(bgm),
        "-vf", f"scale={W}:{H},fps={FPS}",
        "-filter_complex",
        "[1:a]volume=1.0[narr];[2:a]volume=0.06[bg];"
        "[narr][bg]amix=inputs=2:duration=first:dropout_transition=0,"
        "loudnorm=I=-14:TP=-1.5:LRA=11,"
        "alimiter=limit=0.7:attack=5:release=50:level=0[mix]",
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
    if not 30 <= duration <= 45:
        raise RuntimeError(f"duration {duration:.3f}s outside 30-45s")


if __name__ == "__main__":
    if "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = make_audio()
        ends = list(starts[1:]) + [duration]
        print("WORDS", sum(len(s["narr"].split()) for s in SCENES))
        print("SCENE_LENGTHS", [round(ends[i] - starts[i], 3) for i in range(len(SCENES))])
        print("DURATION", duration)
    else:
        build()
