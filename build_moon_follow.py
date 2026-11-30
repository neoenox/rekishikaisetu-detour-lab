"""Build the Short: the Moon seems to follow you because it is far away.

Narration: local Kokoro-82M ``af_heart``. Background: frames from an AI-generated
FreeVideo / MiniMax H3 star-field clip in ``assets/ai_moon_follow/``. Heading and
source cards, position markers, arrows, small labels, the evidence-limit split
and two-line keyword captions are overlays on those AI frames; no vector
artwork, hand-drawn scenery, photo, stock image or real footage is background.
Music: 魔王魂 "Piano 12" at 0.06 volume, not synthetic.

Sources opened directly with ``read`` on 2026-11-30:
  NASA / IPAC Cool Cosmos, "Why does the Moon follow me when I move?"
      https://coolcosmos.ipac.caltech.edu/ask/177-Why-does-the-Moon-follow-me-when-I-move-
      "The Moon appears to follow you because it is very far away, and objects
       like trees and houses that you pass by are very close by comparison."
  NASA Science, "Five Things to Know about the Moon"
      https://science.nasa.gov/solar-system/moon/five-things-to-know-about-the-moon/
      "A good ballpark number to remember is that the Moon is about a quarter
       of a million miles away (that is, 250,000 miles), or about 400 thousand
       kilometers."
  University of Nebraska-Lincoln, NAAP, "Parallax"
      https://astro.unl.edu/naap/distance/parallax.html
      "Parallax is the apparent shift of an object's position relative to
       more distant background objects caused by a change in the observer's
       position." / "When an object is far away, the shift in position of a
       foreground object to the even more distant background becomes too
       small for the eyes and brain to register."

Script: out_en/moon_follow_script.md
Target slot: 2027-01-22 21:30 JST. This build does not upload or schedule.

Optional background generation (run once, before build):
  PYTHONPATH=E:\\yt-shorts-kit python build_moon_follow.py --generate-bg
Audio-only timing check (before the single final assembly):
  PYTHONPATH=E:\\yt-shorts-kit python build_moon_follow.py --audio-check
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
AI_BG = ROOT / "assets" / "ai_moon_follow"
FV_OUTPUT = Path(r"E:\FreeVideo\runtime\ComfyUI\output")
W, H, FPS = 1080, 1920, 24

MODEL = ROOT / "assets" / "tts" / "kokoro" / "kokoro-v1.0.int8.onnx"
VOICES = ROOT / "assets" / "tts" / "kokoro" / "voices-v1.0.bin"
VOICE_NAME = "af_heart"
LANG = "en-us"
SPEED = 0.96
FRAME_TIMES = [0.2, 0.7, 1.2, 1.7, 2.2, 2.7, 3.2]
# Smallest one-pass profile: 320x576, 4 s, 4 steps.
AI_SEED = 20270122
AI_PROMPT = (
    "vertical 9:16 cinematic deep blue night sky, many small sharp stars, faint "
    "milky way haze, a calm dark sky with no Moon in frame, still camera, "
    "no horizon, no people, no text, no letters, no watermark, no logos, no buildings"
)
# Checked, already AI-generated FreeVideo / MiniMax H3 star-field clip.
FALLBACK_CLIP = ROOT / "assets" / "ai_star_twinkle" / "star_twinkle_clip.mp4"
RECORD = AI_BG / "generation_record.json"

SCENES = [
    {"narr": "The Moon is not following you; NASA puts it about four hundred thousand kilometers away.",
     "big": "Not following you", "sub": "About 400,000 km — NASA",
     "src": "Source: NASA Science",
     "kind": "hook", "captions": ["Moon: not following", "NASA: about 400,000 km"]},
    {"narr": "Cool Cosmos says trees pass between you and the Moon, which barely seems to move.",
     "big": "Cool Cosmos", "sub": "Trees pass; Moon stays",
     "src": "Source: Cool Cosmos / IPAC",
     "kind": "near", "captions": ["Trees: shift fast", "Moon: near fixed"]},
    {"narr": "NASA also gives about two hundred fifty thousand miles. Your walk cannot shift that.",
     "big": "250,000 miles", "sub": "About 400,000 km — NASA",
     "src": "Source: NASA Science",
     "kind": "scale", "captions": ["Moon: about 250,000 miles", "A walk: tiny change"]},
    {"narr": "The University of Nebraska calls that parallax: a shift against distant objects when you move.",
     "big": "Parallax", "sub": "Shift against distant objects",
     "src": "Source: University of Nebraska",
     "kind": "parallax", "captions": ["Parallax: moving view", "Near shifts more"]},
    {"narr": "Its page says close shifts are visible; far shifts are too small.",
     "big": "Close objects", "sub": "Far shifts too small",
     "src": "Source: University of Nebraska",
     "kind": "close", "captions": ["Close: shift visible", "Far: too small"]},
    {"narr": "We can say distance causes it. Exact limits are not in sources. We did not check the original paper.",
     "big": "What we can say", "sub": "Original paper: not checked",
     "src": "Sources: NASA / Cool Cosmos / UNL",
     "kind": "split", "captions": ["Distance causes it", "Limits: not in sources"]},
]
FINAL_CARD = dict(SCENES[-1], big="Distance, not pursuit",
                  sub="Original paper: not checked",
                  src="Sources: NASA / Cool Cosmos / UNL")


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
           stroke_width=stroke, stroke_fill=(2, 12, 28, 255))


def moon_marker(d, x, y, r=44):
    d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 246, 218, 245), width=8)
    d.ellipse([x - r + 12, y - r + 12, x + r - 12, y + r - 12],
              fill=(255, 245, 214, 60))


def tree_marker(d, x, y):
    d.line([(x, y), (x, y - 150)], fill=(176, 224, 190, 235), width=12)
    for i in range(3):
        yy = y - 40 - i * 45
        d.line([(x - 48 + i * 10, yy), (x, yy + 28)],
               fill=(176, 224, 190, 235), width=8)
        d.line([(x + 48 - i * 10, yy), (x, yy + 28)],
               fill=(176, 224, 190, 235), width=8)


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


def draw_hook(d):
    """Contrast: a nearby tree marker sweeps; the Moon marker barely moves."""
    d.rounded_rectangle([90, 690, 990, 1130], radius=28, fill=(4, 24, 52, 205))
    tree_marker(d, 210, 1010)
    arrow(d, (270, 1010), (620, 1010), (176, 236, 196, 240), 14, 28)
    fit_text(d, "near tree", 160, 740, 38, "Medium", (205, 245, 215, 255), 280)
    fit_text(d, "fast shift", 410, 740, 38, "Medium", (255, 255, 255, 255), 300)
    moon_marker(d, 835, 900)
    arrow(d, (835, 900), (900, 900), (255, 235, 200, 235), 10, 18)
    fit_text(d, "Moon", 755, 1010, 38, "Medium", (255, 244, 215, 255), 170, center=True)
    fit_text(d, "almost still", 720, 1070, 30, "Regular", (220, 235, 255, 245), 240, center=True)


def draw_near(d):
    """Near trees cross the line of sight; the distant Moon marker stays."""
    d.rounded_rectangle([90, 700, 990, 1200], radius=28, fill=(5, 26, 56, 210))
    d.ellipse([110, 1090, 150, 1130], fill=(255, 255, 255, 240))
    fit_text(d, "you", 95, 1150, 32, "Regular", (230, 240, 255, 245), 90, center=True)
    tree_marker(d, 420, 1040)
    tree_marker(d, 500, 900)
    moon_marker(d, 860, 800)
    d.line([(150, 1110), (420, 1040), (860, 800)], fill=(255, 220, 150, 200), width=8)
    d.line([(150, 1110), (500, 900), (860, 800)], fill=(255, 220, 150, 200), width=8)
    arrow(d, (405, 950), (530, 950), (176, 236, 196, 235), 12, 24)
    fit_text(d, "trees pass", 120, 745, 36, "Medium", (205, 245, 215, 255), 300)
    fit_text(d, "Moon stays", 745, 950, 34, "Medium", (255, 244, 215, 255), 230, center=True)


def draw_scale(d):
    """Second hook: the checked distance scale, with a tiny walking step."""
    d.rounded_rectangle([90, 760, 990, 1190], radius=28, fill=(4, 28, 62, 215))
    d.line([(150, 950), (920, 950)], fill=(150, 205, 250, 220), width=12)
    for x in (150, 920):
        d.line([(x, 910), (x, 990)], fill=(150, 205, 250, 235), width=10)
    d.ellipse([130, 930, 170, 970], fill=(255, 255, 255, 245))
    moon_marker(d, 920, 950, 38)
    arrow(d, (150, 1090), (265, 1090), (176, 236, 196, 235), 10, 20)
    fit_text(d, "one step", 140, 1120, 32, "Regular", (220, 240, 255, 245), 200)
    fit_text(d, "about 250,000 miles", 250, 820, 50, "Bold", (255, 255, 255, 255), 580, center=True)
    fit_text(d, "about 400,000 km", 300, 1040, 38, "Medium", (205, 230, 255, 245), 480, center=True)


def draw_parallax(d):
    """Two observer positions: near marker shifts, far Moon marker hardly does."""
    d.rounded_rectangle([90, 720, 990, 1220], radius=28, fill=(5, 24, 54, 212))
    for x, label in ((180, "A"), (300, "B")):
        d.ellipse([x - 16, 1160, x + 16, 1192], fill=(255, 255, 255, 240))
        fit_text(d, label, x - 20, 1120, 30, "Medium", (230, 240, 255, 245), 50, center=True)
    tree_marker(d, 510, 1020)
    tree_marker(d, 610, 900)
    moon_marker(d, 880, 800)
    d.line([(180, 1170), (510, 1020), (880, 800)], fill=(255, 220, 150, 195), width=8)
    d.line([(300, 1170), (610, 900), (880, 800)], fill=(255, 220, 150, 195), width=8)
    arrow(d, (180, 1240), (300, 1240), (176, 236, 196, 235), 10, 20)
    fit_text(d, "observer moves", 130, 760, 36, "Medium", (255, 255, 255, 255), 360)
    fit_text(d, "near shift large", 650, 1060, 30, "Regular", (205, 245, 215, 245), 300, center=True)
    fit_text(d, "far shift small", 680, 1130, 30, "Regular", (255, 244, 215, 245), 280, center=True)


def draw_close(d):
    d.rounded_rectangle([90, 780, 500, 1210], radius=28, fill=(8, 54, 82, 225))
    d.rounded_rectangle([580, 780, 990, 1210], radius=28, fill=(54, 34, 56, 225))
    fit_text(d, "close", 110, 820, 44, "Bold", (205, 245, 215, 255), 350, center=True)
    fit_text(d, "far", 600, 820, 44, "Bold", (255, 244, 215, 255), 350, center=True)
    tree_marker(d, 230, 1080)
    arrow(d, (270, 1030), (430, 1030), (176, 236, 196, 235), 12, 24)
    moon_marker(d, 790, 1020)
    arrow(d, (790, 1020), (830, 1020), (255, 235, 200, 230), 10, 16)
    fit_text(d, "shift visible", 120, 1130, 34, "Medium", (255, 255, 255, 245), 350, center=True)
    fit_text(d, "too small to see", 600, 1130, 32, "Medium", (255, 255, 255, 245), 360, center=True)


def draw_split(d):
    d.rounded_rectangle([90, 780, 500, 1210], radius=28, fill=(10, 60, 90, 230))
    d.rounded_rectangle([580, 780, 990, 1210], radius=28, fill=(56, 30, 55, 230))
    fit_text(d, "We can say", 120, 840, 46, "Bold", (220, 245, 255, 255), 350)
    fit_text(d, "distance", 120, 950, 38, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "causes it", 120, 1030, 38, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "Not in sources", 610, 840, 44, "Bold", (255, 225, 210, 255), 350)
    fit_text(d, "exact limits", 610, 950, 34, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "not checked", 610, 1030, 34, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "Original paper: not checked", 130, 1250, 32, "Regular",
             (255, 235, 210, 245), 830, center=True)


def draw_finalcard(d):
    arrow(d, (180, 820), (480, 820), (176, 236, 196, 235), 14, 26)
    arrow(d, (700, 1080), (790, 1080), (255, 235, 200, 235), 12, 20)
    fit_text(d, "near tree", 180, 750, 36, "Medium", (205, 245, 215, 245), 220)
    moon_marker(d, 790, 1080, 40)
    fit_text(d, "Moon", 720, 1160, 34, "Medium", (255, 244, 215, 245), 170, center=True)
    fit_text(d, "far away", 680, 1220, 30, "Regular", (220, 235, 255, 245), 240, center=True)


DRAW = {"hook": draw_hook, "near": draw_near, "scale": draw_scale,
        "parallax": draw_parallax, "close": draw_close,
        "split": draw_split, "finalcard": draw_finalcard}


def ai_background(idx):
    path = AI_BG / f"bg{idx}.png"
    if not path.exists():
        raise FileNotFoundError(
            f"missing AI background frame: {path}. Run --generate-bg first; "
            "no vector or photo substitute is allowed."
        )
    img = Image.open(path).convert("RGBA").resize((W, H), Image.LANCZOS)
    shade = Image.new("RGBA", (W, H), (3, 14, 36, 72))
    return Image.alpha_composite(img, shade)


def draw_scene_image(scene, path):
    idx = {"hook": 1, "near": 2, "scale": 3, "parallax": 4,
           "close": 5, "split": 6, "finalcard": 7}
    img = ai_background(idx[scene["kind"]])
    d = ImageDraw.Draw(img, "RGBA")
    DRAW[scene["kind"]](d)
    d.rounded_rectangle([70, 110, W - 70, 430], radius=36, fill=(2, 18, 45, 215))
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


def synth_scene(text, wav_path):
    import soundfile as sf
    from kokoro_onnx import Kokoro
    samples, sr = Kokoro(str(MODEL), str(VOICES)).create(
        text, voice=VOICE_NAME, lang=LANG, speed=SPEED
    )
    sf.write(str(wav_path), samples, sr, subtype="PCM_16")


def make_audio(force=False):
    wavs = []
    for i, scene in enumerate(SCENES, 1):
        wav = OUT / f"moon_follow_scene{i}.wav"
        if force or not wav.exists():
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
    audio = OUT / "moon_follow_narration.wav"
    with wave.open(str(audio), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(frames))
    with wave.open(str(audio), "rb") as wf:
        duration = wf.getnframes() / wf.getframerate()
    (OUT / "moon_follow_scene_starts.json").write_text(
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
    (OUT / "moon_follow.srt").write_text("\n".join(lines), encoding="utf8")


def extract_frames(dest):
    AI_BG.mkdir(parents=True, exist_ok=True)
    for idx, t in enumerate(FRAME_TIMES, 1):
        target = AI_BG / f"bg{idx}.png"
        # Tighter crop from the checked AI clip, as in the dark-sky build.
        vf = "crop=192:344:64:56,scale=1080:1920"
        cmd = [FFMPEG, "-y", "-ss", f"{t:.2f}", "-i", str(dest),
               "-frames:v", "1", "-vf", vf, str(target)]
        subprocess.run(cmd, check=True, capture_output=True)
    print("AI_CLIP", dest)
    print("AI_FRAMES", [str(AI_BG / f"bg{i}.png") for i in range(1, 8)])


def write_record(record):
    RECORD.write_text(json.dumps(record, indent=2), encoding="utf8")
    print("GENERATION_RECORD", RECORD)


def reuse_checked_clip(reason, record):
    """Only a checked AI-generated star-field clip may substitute on failure."""
    if not FALLBACK_CLIP.exists():
        raise RuntimeError(f"generation failed ({reason}) and fallback clip is missing")
    dest = AI_BG / "moon_follow_reused_clip.mp4"
    shutil.copyfile(FALLBACK_CLIP, dest)
    extract_frames(dest)
    record.update({
        "result": "fallback_reused",
        "reason": reason,
        "fallback_clip": str(FALLBACK_CLIP),
        "copied_to": str(dest),
        "deviation": ("One low-memory FreeVideo job could not be submitted; an already "
                      "checked AI-generated FreeVideo / MiniMax H3 star-field clip was "
                      "reused. No vector art, photo, stock image or real footage was used."),
    })
    write_record(record)
    print("DEVIATION", reason)
    print("BACKGROUND_REUSED", dest)


def generate_background():
    """Queue at most one low-memory FreeVideo job; reuse a checked AI clip on failure."""
    sys.path.insert(0, r"E:\yt-shorts-kit")
    from ytkit import freevideo
    AI_BG.mkdir(parents=True, exist_ok=True)
    record = {"attempt": "moon_follow_only", "seed": AI_SEED,
              "prompt": AI_PROMPT, "profile": "320x576, 4.0 s, fastest, 4 steps",
              "queue_state": None, "prompt_id": None, "status": None}
    try:
        running, pending = freevideo.queue_state()
        record["queue_state"] = [running, pending]
        print("QUEUE_BEFORE", running, pending)
        if running or pending:
            raise RuntimeError(f"queue busy: {running} running, {pending} pending")
        graph = freevideo.graph(AI_PROMPT, 320, 576, 4.0, seed=AI_SEED,
                                quality="fastest", base_steps=4)
        response = freevideo.post("/prompt", {"prompt": graph}, timeout=90)
        pid = response.get("prompt_id")
        if not pid:
            raise RuntimeError(f"no prompt id: {response}")
        record["prompt_id"] = pid
        print("PROMPT_ID", pid)
        entry, status = freevideo.wait(pid, limit=1800, poll=15)
        record["status"] = status
        if entry is None:
            raise RuntimeError(f"generation failed: {status}")
        clip = freevideo.video_of(entry, output_root=FV_OUTPUT)
        if clip is None or not Path(clip).exists():
            raise RuntimeError(f"no mp4 produced: status={status}, outputs={entry.get('outputs')}")
        dest = AI_BG / "moon_follow_clip.mp4"
        shutil.copyfile(clip, dest)
        extract_frames(dest)
        record.update({"result": "new_clip", "clip": str(dest)})
        write_record(record)
        print("BACKGROUND_NEW", dest)
    except Exception as exc:
        reuse_checked_clip(str(exc), record)


def build(force=False):
    audio, starts, duration = make_audio(force=force)
    make_srt(starts, duration)
    ends = list(starts[1:]) + [duration]
    lengths = [ends[i] - starts[i] for i in range(len(SCENES))]
    for i, length in enumerate(lengths, 1):
        if not 3 <= length <= 9:
            raise RuntimeError(f"scene {i} length {length:.3f}s outside 3-9s")
    final_at = ends[-1] - 3.0
    if not starts[-1] < final_at < duration:
        raise RuntimeError("final card does not fit inside the closing scene")
    final_card = OUT / "moon_follow_overlay7.png"
    draw_scene_image(dict(FINAL_CARD, kind="finalcard"), final_card)
    lines = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"moon_follow_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        if i + 1 < len(SCENES):
            lines += [f"file '{img}'", f"duration {ends[i] - starts[i]:.3f}"]
        else:
            lines += [f"file '{img}'", f"duration {final_at - starts[i]:.3f}",
                      f"file '{final_card}'", f"duration {ends[i] - final_at:.3f}"]
    lines.append(f"file '{final_card}'")
    (OUT / "moon_follow_list.txt").write_text("\n".join(lines), encoding="utf8")

    bgm = ROOT / "assets" / "bgm_maou" / "maou_bgm_piano12.mp3"
    final = OUT / "moon_follow_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "moon_follow_list.txt"),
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
    print("SCENE_LENGTHS", lengths)
    print("DURATION", duration)
    print("FINAL_CARD_AT", final_at)
    if not 30 <= duration <= 45:
        raise RuntimeError(f"duration {duration:.3f}s outside 30-45s")


if __name__ == "__main__":
    if "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        audio, starts, duration = make_audio(force=True)
        ends = list(starts[1:]) + [duration]
        print("AUDIO_CHECK", json.dumps({
            "duration": duration,
            "words": sum(len(s["narr"].split()) for s in SCENES),
            "scene_starts": starts,
            "scene_lengths": [ends[i] - starts[i] for i in range(len(SCENES))],
        }))
        if not 30 <= duration <= 45:
            raise RuntimeError(f"duration {duration:.3f}s outside 30-45s")
    else:
        build(force="--force-audio" in sys.argv)
