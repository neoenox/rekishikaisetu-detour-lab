r"""Build the Short: a 500 km X-ray CubeSat that sensed the thermosphere.

Narration: local Kokoro-82M af_heart. Background: six perceptually different
AI-generated images made through one serialized FreeVideo job per scene
(FreeVideo / MiniMax H3). On failure, an unused pre-vetted AI frame from the
fallback pool is used and recorded; no same-clip frames, vector art, photos or
real footage. Heading cards, source labels and two-line keyword captions are
overlays. Music: 魔王魂 "Piano 12" at 0.06, not synthetic.

Sources opened on 2026-12-02:
  Ibaraki University (English) https://en.www.ibaraki.ac.jp/news/n/2026/12/02015102.html
  Earth, Planets and Space DOI 10.1186/s40623-026-02557-x
  Scientific Reports DOI 10.1038/s41598-026-72547-2
Script: out_en/ninjasat_thermosphere_script.md

Commands (PowerShell, from the repo root):
  $env:PYTHONPATH = 'E:\yt-shorts-kit'
  & 'C:\Users\neoen\AppData\Local\Programs\Python\Python312\python.exe' build_ninjasat_thermosphere.py --prepare-fallback
  & 'C:\Users\neoen\AppData\Local\Programs\Python\Python312\python.exe' build_ninjasat_thermosphere.py --generate-bg
  & 'C:\Users\neoen\AppData\Local\Programs\Python\Python312\python.exe' build_ninjasat_thermosphere.py --audio-check
  & 'C:\Users\neoen\AppData\Local\Programs\Python\Python312\python.exe' build_ninjasat_thermosphere.py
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
AI_BG = ROOT / "assets" / "ai_ninjasat_thermosphere"
FALLBACK = AI_BG / "fallback_pool"
W, H, FPS = 1080, 1920, 24

MODEL = ROOT / "assets" / "tts" / "kokoro" / "kokoro-v1.0.int8.onnx"
VOICES = ROOT / "assets" / "tts" / "kokoro" / "voices-v1.0.bin"
VOICE_NAME = "af_heart"
LANG = "en-us"
SPEED = 1.00

AI_PROMPTS = [
    "vertical 9:16 cinematic view of a small dark X-ray astronomy satellite in low Earth orbit, "
    "Earth's blue limb below, deep star field, cold sunlight on metal panels, slow drift, "
    "no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 abstract visual of faint radio navigation signal arcs around a small satellite, "
    "glowing dots and thin orbital paths over dark blue space, calm scientific mood, "
    "no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 cinematic six-unit cube satellite about five hundred kilometers above Earth, "
    "sun-synchronous polar orbit, thin orange atmospheric glow at the horizon, tiny scale, "
    "no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 scene of two distant satellites at different heights above a blue atmosphere, "
    "one near the poles and one at lower latitude, subtle layered airglow, wide quiet composition, "
    "no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 cinematic polar region of Earth at night with aurora curtains and a faint "
    "satellite track crossing the pole, geomagnetic storm glow, dark ocean and ice below, "
    "no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 wide quiet view of Earth's curved horizon from low orbit with a barely visible "
    "small satellite, soft uncertainty and haze, calm ending, "
    "no people, no text, no letters, no watermark, no logos",
]
AI_SEEDS = [2026120201, 2026120202, 2026120203, 2026120204, 2026120205, 2026120206]

SCENES = [
    dict(narr="Built to see X-rays, not air, it still sensed the atmosphere, lagging the Sun by one to three days.",
         big="Not built for air", sub="1-3 day lag — Ibaraki University",
         src="Source: Ibaraki University, 2026-12-02",
         captions=["Not built for air", "1-3 day lag — Ibaraki University"], kind="hook"),
    dict(narr="Position data did it. A navigation receiver tracked the orbit, Ibaraki University says.",
         big="Position data", sub="navigation receiver — Ibaraki University",
         src="Source: Ibaraki University, 2026-12-02",
         captions=["Position data", "navigation receiver — Ibaraki University"], kind="receiver"),
    dict(narr="Ninja Sat is a six-unit CubeSat about five hundred kilometers up. Data from April to November twenty twenty-four.",
         big="6U CubeSat; April–November 2024", sub="about 500 km — Ibaraki University",
         src="Source: Ibaraki University / Earth, Planets and Space",
         captions=["6U CubeSat; April–November 2024", "about 500 km — Ibaraki University"], kind="cube"),
    dict(narr="In Earth, Planets and Space, the decay correlated with two missions' density readings.",
         big="Spearman 0.85-0.92", sub="Swarm / GRACE-FO — Earth, Planets and Space",
         src="Source: Earth, Planets and Space (2026-10-19)",
         captions=["Spearman 0.85-0.92", "Swarm / GRACE-FO — Earth, Planets and Space"], kind="density"),
    dict(narr="The polar-cap index led or coincided with the response by up to three hours, Scientific Reports says.",
         big="Polar-cap index", sub="up to 3 h ahead — Scientific Reports",
         src="Source: Scientific Reports (2026-10-02)",
         captions=["Polar-cap index", "up to 3 h ahead — Scientific Reports"], kind="polar"),
    dict(narr="We can say the signal is there. We cannot say yet how long the lag really is.",
         big="Can say: signal found", sub="Cannot say: exact lag",
         src="Sources: Ibaraki University / both journals",
         captions=["Can say: signal found", "Cannot say: exact lag"], kind="split"),
]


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


def prepare_fallback():
    """Six already checked AI frames from earlier builds, used only if generation fails."""
    sources = [
        ROOT / "assets" / "ai_dark_sky" / "bg1.png",
        ROOT / "assets" / "ai_star_twinkle" / "bg1.png",
        ROOT / "assets" / "ai_fog_cloud" / "bg1.png",
        ROOT / "assets" / "ai_cloud_float" / "bg1.png",
        ROOT / "assets" / "ai_dew_point" / "bg1.png",
        ROOT / "assets" / "ai_hot_road_mirage" / "bg1.png",
    ]
    FALLBACK.mkdir(parents=True, exist_ok=True)
    for i, src in enumerate(sources, 1):
        if not src.is_file():
            raise FileNotFoundError(str(src))
        shutil.copyfile(src, FALLBACK / ("%02d.png" % i))
    from check_backgrounds import assert_distinct_backgrounds
    assert_distinct_backgrounds([FALLBACK / ("%02d.png" % i) for i in range(1, 7)])
    print("FALLBACK_READY", FALLBACK)


def generate_background():
    from background_generator import generate_backgrounds
    entries = generate_backgrounds(AI_PROMPTS, AI_SEEDS, AI_BG, FFMPEG,
                                   fallback_pool=FALLBACK, frame_seconds=1.0)
    print("BACKGROUND_ENTRIES", len(entries))
    for e in entries:
        print("BG", e["index"], e.get("source"), e.get("error"))


def wav_duration(path):
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / w.getframerate()


def synth_scene(text, wav_path):
    import soundfile as sf
    from kokoro_onnx import Kokoro
    samples, sr = Kokoro(str(MODEL), str(VOICES)).create(
        text, voice=VOICE_NAME, lang=LANG, speed=SPEED)
    sf.write(str(wav_path), samples, sr, subtype="PCM_16")


def make_audio():
    wavs = []
    for i, scene in enumerate(SCENES, 1):
        wav = OUT / ("ninjasat_thermosphere_scene%d.wav" % i)
        if not wav.exists():
            synth_scene(scene["narr"], wav)
        wavs.append(wav)
    frames, starts = [], []
    acc = 0.0
    rate = 24000
    for i, p in enumerate(wavs):
        with wave.open(str(p), "rb") as w:
            rate = w.getframerate()
            dur = w.getnframes() / rate
            frames.append(w.readframes(w.getnframes()))
        starts.append(acc)
        acc += dur
        if i < len(wavs) - 1:
            frames.append(b"\x00\x00" * int(rate * 0.10))
            acc += 0.10
    frames.append(b"\x00\x00" * int(rate * 0.6))
    audio = OUT / "ninjasat_thermosphere_narration.wav"
    with wave.open(str(audio), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(frames))
    duration = wav_duration(audio)
    (OUT / "ninjasat_thermosphere_scene_starts.json").write_text(
        json.dumps({"scene_starts": starts, "audio_duration": duration}), encoding="utf8")
    return audio, starts, duration


def stamp(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return "%02d:%02d:%02d,%03d" % (h, m, s, ms)


def make_srt(starts, duration):
    ends = [starts[i + 1] - 0.1 for i in range(len(starts) - 1)] + [duration - 0.1]
    lines = []
    for i, scene in enumerate(SCENES):
        lines += [str(i + 1), stamp(starts[i]) + " --> " + stamp(ends[i]),
                  scene["narr"], ""]
    (OUT / "ninjasat_thermosphere.srt").write_text("\n".join(lines), encoding="utf8")


def draw_scene_image(scene, bg_path, path):
    img = Image.open(bg_path).convert("RGBA")
    if img.size != (W, H):
        img = img.resize((W, H), Image.LANCZOS)
    shade = Image.new("RGBA", (W, H), (4, 16, 38, 58))
    img = Image.alpha_composite(img, shade)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([70, 110, W - 70, 470], radius=36, fill=(2, 18, 45, 215))
    fit_text(d, scene["big"], 110, 155, 62, "Bold", (255, 255, 255, 255), 870, stroke=3)
    fit_text(d, scene["sub"], 110, 275, 38, "Regular", (205, 230, 255, 255), 870, stroke=3)
    fit_text(d, scene["src"], 110, 375, 30, "Regular", (160, 200, 240, 255), 870, stroke=3)
    d.rectangle([0, 1400, W, 1660], fill=(0, 10, 30, 220))
    y = 1440
    for line in scene["captions"][:2]:
        fit_text(d, line, 90, y, 40, "Medium", (255, 255, 255, 255), 900, center=True, stroke=3)
        y += 76
    d.text((70, 1875), "THE DETOUR LAB", font=font(32, "Regular"),
           fill=(255, 255, 255, 255))
    img.save(path)


def build():
    for i in range(1, len(SCENES) + 1):
        p = AI_BG / ("bg%d.png" % i)
        if not p.is_file():
            raise FileNotFoundError(
                str(p) + " — run --generate-bg first; no vector or photo substitute is allowed.")
    from check_backgrounds import assert_distinct_backgrounds
    assert_distinct_backgrounds([AI_BG / ("bg%d.png" % i) for i in range(1, len(SCENES) + 1)])
    audio, starts, duration = make_audio()
    make_srt(starts, duration)
    ends = list(starts[1:]) + [duration]
    lengths = [ends[i] - starts[i] for i in range(len(SCENES))]
    for i, length in enumerate(lengths, 1):
        if not 3 <= length <= 9:
            raise RuntimeError("scene %d length %.3fs outside 3-9s" % (i, length))
    lines = []
    for i, scene in enumerate(SCENES):
        img = OUT / ("ninjasat_thermosphere_overlay%d.png" % (i + 1))
        draw_scene_image(scene, AI_BG / ("bg%d.png" % (i + 1)), img)
        lines += ["file '" + str(img) + "'", "duration %.3f" % lengths[i]]
    (OUT / "ninjasat_thermosphere_list.txt").write_text("\n".join(lines), encoding="utf8")
    bgm = ROOT / "assets" / "bgm_maou" / "maou_bgm_piano12.mp3"
    final = OUT / "ninjasat_thermosphere.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "ninjasat_thermosphere_list.txt"),
        "-i", str(audio), "-i", str(bgm),
        "-vf", "scale=%d:%d,fps=%d" % (W, H, FPS),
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
    if not 30 <= duration <= 45:
        raise RuntimeError("duration %.3fs outside 30-45s" % duration)


if __name__ == "__main__":
    if "--prepare-fallback" in sys.argv:
        prepare_fallback()
    elif "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = make_audio()
        ends = list(starts[1:]) + [duration]
        print("WORDS", sum(len(s["narr"].split()) for s in SCENES))
        print("SCENE_LENGTHS", [round(ends[i] - starts[i], 3) for i in range(len(SCENES))])
        print("DURATION", duration)
    else:
        build()
