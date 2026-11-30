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
AI_BG = ROOT / "assets" / "ai_soap_bubble_colors"
FV_OUTPUT = Path(r"E:\FreeVideo\runtime\ComfyUI\output")

W, H, FPS = 1080, 1920, 24

MODEL = ROOT / "assets" / "tts" / "kokoro" / "kokoro-v1.0.int8.onnx"
VOICES = ROOT / "assets" / "tts" / "kokoro" / "voices-v1.0.bin"
VOICE_NAME = "af_heart"
LANG = "en-us"
SPEED = 0.88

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
        wav = OUT / f"soap_bubble_colors_scene{i}.wav"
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
    audio = OUT / "soap_bubble_colors_narration.wav"
    with wave.open(str(audio), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(frames))
    with wave.open(str(audio), "rb") as wf:
        duration = wf.getnframes() / wf.getframerate()
    (OUT / "soap_bubble_colors_scene_starts.json").write_text(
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
    (OUT / "soap_bubble_colors.srt").write_text("\n".join(lines), encoding="utf8")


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
    sys.path.insert(0, r"E:\yt-shorts-kit")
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
    audio, starts, duration = make_audio()
    make_srt(starts, duration)
    ends = list(starts[1:]) + [duration]
    final_at = starts[5] + 1.8
    assert starts[5] < final_at < duration
    final_card = OUT / "soap_bubble_colors_overlay7.png"
    draw_scene_image(FINAL_CARD, final_card)
    lines = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"soap_bubble_colors_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        if i + 1 < len(SCENES):
            lines += [f"file '{img}'", f"duration {ends[i] - starts[i]:.3f}"]
        else:
            lines += [f"file '{img}'", f"duration {final_at - starts[i]:.3f}",
                      f"file '{final_card}'", f"duration {ends[i] - final_at:.3f}"]
    lines.append(f"file '{final_card}'")
    (OUT / "soap_bubble_colors_list.txt").write_text("\n".join(lines), encoding="utf8")

    bgm = ROOT / "assets" / "bgm_maou" / "maou_bgm_piano12.mp3"
    final = OUT / "soap_bubble_colors_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "soap_bubble_colors_list.txt"),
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
    print("SCENE_SPANS", [round(ends[i] - starts[i], 3) for i in range(len(SCENES))])
    print("DURATION", duration)
    print("FINAL_CARD_AT", final_at)
    if not 30 <= duration <= 45:
        raise RuntimeError(f"duration {duration:.3f}s outside 30-45s")
    if any(not 3 <= ends[i] - starts[i] <= 9 for i in range(len(SCENES))):
        raise RuntimeError("a scene is outside the 3-9 s rule")


if __name__ == "__main__":
    if "--generate-bg" in sys.argv:
        generate_background()
    else:
        build()
