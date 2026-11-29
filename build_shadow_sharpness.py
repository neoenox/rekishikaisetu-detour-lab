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
import json
import shutil
import subprocess
import sys
import wave
from array import array
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from detour_ffmpeg import ffmpeg as _ffmpeg
FFMPEG = _ffmpeg()

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_shadow_sharpness"
W, H, FPS = 1080, 1920, 24

MODEL = ROOT / "assets" / "tts" / "kokoro" / "kokoro-v1.0.int8.onnx"
VOICES = ROOT / "assets" / "tts" / "kokoro" / "voices-v1.0.bin"
VOICE_NAME = "af_heart"
LANG = "en-us"
SPEED = 0.88

KIT = Path(r"E:\yt-shorts-kit")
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


def font(size, variation):
    f = ImageFont.truetype("C:/Windows/Fonts/NotoSansJP-VF.ttf", size)
    f.set_variation_by_name(variation)
    return f


def fit_text(d, text, x, y, size, variation, fill, max_w, center=False, stroke=0):
    while size > 24:
        f = font(size, variation)
        if d.textbbox((0, 0), text, font=f)[2] <= max_w:
            break
        size -= 4
    f = font(size, variation)
    if center:
        x = (W - d.textbbox((0, 0), text, font=f)[2]) // 2
    d.text((x, y), text, font=f, fill=fill, stroke_width=stroke,
           stroke_fill=(2, 14, 34, 255))


def generate_ai_background():
    """Queue exactly one low-memory FreeVideo clip; never fall back to artwork."""
    sys.path.insert(0, str(KIT))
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


def arrow(d, p1, p2, color, width=10, head=24):
    d.line([p1, p2], fill=color, width=width)
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    length = max(1.0, (dx * dx + dy * dy) ** 0.5)
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    for s in (-1, 1):
        q = (p2[0] - ux * head + s * px * head * 0.55,
             p2[1] - uy * head + s * py * head * 0.55)
        d.line([p2, q], fill=color, width=width)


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
    fit_text(d, "Sources: NASA / CU Boulder / Exploratorium", 120, 1290, 29,
             "Regular", (220, 235, 255, 245), 840, center=True)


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
    d.rounded_rectangle([70, 470, W - 70, 750], radius=36, fill=(2, 14, 38, 212))
    fit_text(d, scene["big"], 110, 505, 76, "Bold", (255, 255, 255, 255), 880, stroke=3)
    fit_text(d, scene["sub"], 110, 615, 42, "Regular", (215, 235, 255, 255), 880, stroke=3)
    fit_text(d, scene["src"], 110, 685, 32, "Regular", (170, 210, 245, 255), 880, stroke=3)
    d.rectangle([0, 1400, W, 1660], fill=(0, 10, 30, 215))
    y = 1440
    for line in scene["captions"][:2]:
        fit_text(d, line, 0, y, 58, "Medium", (255, 255, 255, 255), 1000,
                 center=True, stroke=3)
        y += 72
    d.text((70, 1875), "THE DETOUR LAB", font=font(32, "Regular"),
           fill=(255, 255, 255, 255))
    img.save(path)


_KOKORO = None


def synth_scene(text, wav_path):
    global _KOKORO
    import soundfile as sf
    if _KOKORO is None:
        from kokoro_onnx import Kokoro
        _KOKORO = Kokoro(str(MODEL), str(VOICES))
    samples, sr = _KOKORO.create(text, voice=VOICE_NAME, lang=LANG, speed=SPEED)
    sf.write(str(wav_path), samples, sr, subtype="PCM_16")


def trim_leading_silence(wav_path):
    """Remove the silent samples Kokoro puts before the first spoken word."""
    with wave.open(str(wav_path), "rb") as w:
        rate = w.getframerate()
        raw = w.readframes(w.getnframes())
    samples = array("h", raw)
    if not samples:
        return rate
    peak = max(abs(v) for v in samples)
    threshold = max(200, peak // 100)
    first = next((i for i, v in enumerate(samples) if abs(v) > threshold), 0)
    keep = max(0, first - int(rate * 0.005))
    if keep:
        samples = samples[keep:]
        with wave.open(str(wav_path), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(rate)
            w.writeframes(samples.tobytes())
    return rate


def fit_to_frames(samples, rate, frames):
    if len(samples) < frames:
        return samples + array("h", [0]) * (frames - len(samples))
    return samples[:frames]


def make_audio():
    wavs = []
    for i, scene in enumerate(SCENES, 1):
        wav = OUT / f"shadow_sharpness_scene{i}.wav"
        synth_scene(scene["narr"], wav)
        trim_leading_silence(wav)
        wavs.append(wav)

    pieces, rate = [], None
    for p in wavs:
        with wave.open(str(p), "rb") as w:
            rate = w.getframerate()
            pieces.append(array("h", w.readframes(w.getnframes())))

    starts, acc = [], 0.0
    for piece in pieces:
        starts.append(acc)
        acc += len(piece) / rate + 0.2
    duration = acc + 0.8

    frames = []
    for i, piece in enumerate(pieces):
        span = (starts[i + 1] - starts[i] - 0.2) if i < len(pieces) - 1 else (duration - starts[i] - 1.0)
        fitted = fit_to_frames(piece, rate, int(round(span * rate)))
        with wave.open(str(wavs[i]), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(rate)
            w.writeframes(fitted.tobytes())
        frames.append(fitted)
        if i < len(pieces) - 1:
            frames.append(array("h", [0]) * int(rate * 0.2))
    frames.append(array("h", [0]) * int(rate * 1.0))

    audio = OUT / "shadow_sharpness_narration.wav"
    with wave.open(str(audio), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(piece.tobytes() for piece in frames))
    with wave.open(str(audio), "rb") as wf:
        real_duration = wf.getnframes() / wf.getframerate()
    (OUT / "shadow_sharpness_scene_starts.json").write_text(
        json.dumps({"scene_starts": starts, "audio_duration": real_duration}), encoding="utf8"
    )
    return audio, starts, real_duration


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
    (OUT / "shadow_sharpness.srt").write_text("\n".join(lines), encoding="utf8")


def build():
    audio, starts, duration = make_audio()
    if not 30.0 <= duration <= 45.0:
        raise RuntimeError(f"audio duration {duration:.3f}s is outside 30-45s")
    make_srt(starts, duration)
    ends = list(starts[1:]) + [duration]
    final_at = starts[5] + 2.0
    assert starts[5] < final_at < duration
    final_card = OUT / "shadow_sharpness_overlay7.png"
    draw_scene_image(FINAL_CARD, final_card)
    lines = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"shadow_sharpness_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        if i + 1 < len(SCENES):
            lines += [f"file '{img}'", f"duration {ends[i] - starts[i]:.3f}"]
        else:
            lines += [f"file '{img}'", f"duration {final_at - starts[i]:.3f}",
                      f"file '{final_card}'", f"duration {ends[i] - final_at:.3f}"]
    lines.append(f"file '{final_card}'")
    (OUT / "shadow_sharpness_list.txt").write_text("\n".join(lines), encoding="utf8")

    bgm = ROOT / "assets" / "bgm_maou" / "maou_bgm_piano12.mp3"
    final = OUT / "shadow_sharpness_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0",
        "-i", str(OUT / "shadow_sharpness_list.txt"),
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
        audio, starts, duration = make_audio()
        print("DURATION", duration)
        print("SCENE_STARTS", starts)
    else:
        build()
