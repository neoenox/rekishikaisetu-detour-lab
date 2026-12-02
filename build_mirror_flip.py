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
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from detour_ffmpeg import ffmpeg as _ffmpeg
FFMPEG = _ffmpeg()

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_mirror_flip"
FV_OUTPUT = Path(r"E:\FreeVideo\runtime\ComfyUI\output")
W, H, FPS = 1080, 1920, 24

MODEL = ROOT / "assets" / "tts" / "kokoro" / "kokoro-v1.0.int8.onnx"
VOICES = ROOT / "assets" / "tts" / "kokoro" / "voices-v1.0.bin"
VOICE_NAME = "af_heart"
LANG = "en-us"
SPEED = 0.88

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
    shade = Image.new("RGBA", (W, H), (4, 16, 38, 64))
    return Image.alpha_composite(img, shade)


def arrow(d, p1, p2, color, width=12, head=26):
    d.line([p1, p2], fill=color, width=width)
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    length = max(1.0, (dx * dx + dy * dy) ** 0.5)
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    for s in (-1, 1):
        q = (p2[0] - ux * head + s * px * head * 0.55,
             p2[1] - uy * head + s * px * head * 0.55)
        d.line([p2, q], fill=color, width=width)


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
        wav = OUT / f"mirror_flip_scene{i}.wav"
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
    audio = OUT / "mirror_flip_narration.wav"
    with wave.open(str(audio), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(frames))
    with wave.open(str(audio), "rb") as wf:
        duration = wf.getnframes() / wf.getframerate()
    (OUT / "mirror_flip_scene_starts.json").write_text(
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
    (OUT / "mirror_flip.srt").write_text("\n".join(lines), encoding="utf8")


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
    sys.path.insert(0, r"E:\yt-shorts-kit")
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
    audio, starts, duration = make_audio()
    make_srt(starts, duration)
    ends = list(starts[1:]) + [duration]
    final_at = starts[5] + 1.8
    assert starts[5] < final_at < duration
    final_card = OUT / "mirror_flip_overlay7.png"
    draw_scene_image(FINAL_CARD, final_card)
    lines = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"mirror_flip_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        if i + 1 < len(SCENES):
            lines += [f"file '{img}'", f"duration {ends[i] - starts[i]:.3f}"]
        else:
            lines += [f"file '{img}'", f"duration {final_at - starts[i]:.3f}",
                      f"file '{final_card}'", f"duration {ends[i] - final_at:.3f}"]
    lines.append(f"file '{final_card}'")
    (OUT / "mirror_flip_list.txt").write_text("\n".join(lines), encoding="utf8")

    bgm = ROOT / "assets" / "bgm_maou" / "maou_bgm_piano12.mp3"
    final = OUT / "mirror_flip_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "mirror_flip_list.txt"),
        "-i", str(audio), "-i", str(bgm),
        "-vf", f"scale={W}:{H},fps={FPS}",
        "-filter_complex",
        "[1:a]volume=1.0[narr];[2:a]volume=0.06[bg];"
        "[narr][bg]amix=inputs=2:duration=first:dropout_transition=0,loudnorm=I=-14:TP=-1.5:LRA=11[mix]",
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
    if not 30 <= duration <= 45:
        raise RuntimeError(f"duration {duration:.3f}s outside 30-45s")


if __name__ == "__main__":
    if "--generate-bg" in sys.argv:
        generate_background()
    else:
        build()
