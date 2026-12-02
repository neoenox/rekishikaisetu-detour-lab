"""Build the Short: icebergs look blue even though snow looks white.

The narration WAV and scene starts are reused from the built episode; scene 4
was later re-synthesized with "The United States Geological Survey" and fitted
to its original 11.03125 s span so all timings stayed unchanged. The visuals
are purpose-drawn Pillow diagram frames, and the BGM is at 0.06. The diagrams
are made for this video: no AI video, no real footage, no photo.

Sources opened and read on 2026-11-27:
  NOAA National Ocean Service https://oceanservice.noaa.gov/facts/iceberg-color.html
  NASA Science               https://science.nasa.gov/blogs/earth-matters/2015/02/06/flipped-dirty-amazing-icebergs/
  USGS                       https://www.usgs.gov/faqs/why-glacier-ice-blue
  NSIDC                      https://nsidc.org/learn/parts-cryosphere/snow/science-snow
Script: out_en/iceberg_script.md
"""
import json
import math
import subprocess
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from detour_ffmpeg import ffmpeg as _ffmpeg
FFMPEG = _ffmpeg()

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
W, H, FPS = 1080, 1920, 24

MODEL = ROOT / "assets" / "tts" / "kokoro" / "kokoro-v1.0.int8.onnx"
VOICES = ROOT / "assets" / "tts" / "kokoro" / "voices-v1.0.bin"
VOICE_NAME = "af_heart"
LANG = "en-us"
SPEED = 0.88

SCENES = [
    {"narr": "Snow looks white. One meter down, it can look blue.",
     "big": "Snow looks white", "sub": "One meter down: blue", "src": "Source: NSIDC",
     "kind": "snow", "captions": ["Snow looks white", "One meter: blue — NSIDC"]},
    {"narr": "NOAA and the National Snow and Ice Data Center point to bubbles and depth.",
     "big": "Air bubbles + depth", "sub": "Two things to check", "src": "Source: NOAA / NSIDC",
     "kind": "bubbles", "captions": ["Air bubbles", "Depth — NOAA / NSIDC"]},
    {"narr": "NOAA says tiny bubbles and crystal edges reflect all visible wavelengths equally. So the surface looks white.",
     "big": "All wavelengths", "sub": "Reflected equally — NOAA", "src": "Source: NOAA",
     "kind": "reflect", "captions": ["Bubbles reflect all", "White surface — NOAA"]},
    {"narr": "NOAA and NASA say bubbles are squeezed out; red is absorbed, blue returns. The United States Geological Survey adds: longer path, bluer ice.",
     "big": "Dense ice", "sub": "Longer path, bluer — USGS", "src": "Source: NOAA / NASA / USGS",
     "kind": "absorb", "captions": ["Red absorbed, blue back", "Longer path, bluer — USGS"]},
    {"narr": "We can say bubbles and path length explain the blue. Their share, we cannot say yet. White snow, blue ice.",
     "big": "What we cannot say", "sub": "Original paper: not checked",
     "src": "Source: NOAA / NASA / USGS / NSIDC",
     "kind": "summary", "captions": ["Bubbles + path", "White snow, blue ice"]},
]


def font(size, variation):
    f = ImageFont.truetype("C:/Windows/Fonts/NotoSansJP-VF.ttf", size)
    f.set_variation_by_name(variation)
    return f


def bg_gradient(top, bottom):
    img = Image.new("RGB", (W, H), top)
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(top[k] * (1 - t) + bottom[k] * t) for k in range(3))
        d.line([(0, y), (W, y)], fill=c)
    return img


def arrow(d, p1, p2, color, width=8, head=22):
    d.line([p1, p2], fill=color, width=width)
    ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    for delta in (2.55, -2.55):
        q = (p2[0] + head * math.cos(ang + delta),
             p2[1] + head * math.sin(ang + delta))
        d.line([p2, q], fill=color, width=width)


def crystal(d, cx, cy, r, color):
    for k in range(6):
        a = k * math.pi / 3
        ex, ey = cx + r * math.cos(a), cy + r * math.sin(a)
        d.line([(cx, cy), (ex, ey)], fill=color, width=4)
        for f in (0.55, 0.8):
            bx, by = cx + r * f * math.cos(a), cy + r * f * math.sin(a)
            for s in (-1, 1):
                ba = a + s * 0.6
                d.line([(bx, by), (bx + r * 0.18 * math.cos(ba),
                                   by + r * 0.18 * math.sin(ba))], fill=color, width=3)


def draw_snow(d):
    for cx, cy, r in [(230, 570, 34), (440, 640, 26), (680, 560, 30), (860, 660, 24)]:
        crystal(d, cx, cy, r, (255, 255, 255, 235))
    pts = [(x, 760 + 16 * math.sin(x / 90.0)) for x in range(40, 1040, 12)]
    d.line(pts, fill=(255, 255, 255, 255), width=14)
    for i in range(46):
        x = 70 + (i * 137) % 940
        y = 820 + (i * 211) % 440
        r = 4 + (i % 5)
        d.ellipse([x - r, y - r, x + r, y + r],
                  fill=(235, 248, 255, 150), outline=(120, 170, 205, 170), width=2)
    d.line([(960, 760), (960, 1270)], fill=(15, 60, 95, 220), width=6)
    for y in (760, 1015, 1270):
        d.line([(940, y), (980, y)], fill=(15, 60, 95, 220), width=6)
    d.text((865, 1290), "1 m", font=font(38, "Bold"), fill=(15, 60, 95, 240))


def draw_bubbles(d):
    d.rounded_rectangle([90, 520, 500, 1280], radius=28,
                        fill=(245, 251, 255, 235), outline=(150, 190, 215, 220), width=5)
    d.rounded_rectangle([580, 520, 990, 1280], radius=28,
                        fill=(60, 135, 190, 235), outline=(20, 80, 130, 220), width=5)
    for i in range(58):
        x = 115 + (i * 83) % 360
        y = 560 + (i * 149) % 680
        r = 6 + (i % 4) * 3
        d.ellipse([x - r, y - r, x + r, y + r],
                  fill=(255, 255, 255, 190), outline=(120, 170, 205, 220), width=2)
    for i in range(26):
        x = 605 + (i * 79) % 360
        y = 560 + (i * 131) % 680
        r = 12 + (i % 3) * 4
        d.ellipse([x - r, y - r, x + r, y + r],
                  fill=(175, 220, 245, 120), outline=(225, 245, 255, 180), width=2)
    arrow(d, (510, 900), (575, 900), (255, 255, 255, 235), width=10, head=26)
    d.text((170, 1320), "snow", font=font(40, "Bold"), fill=(20, 70, 110, 240))
    d.text((700, 1320), "ice", font=font(40, "Bold"), fill=(235, 248, 255, 250))


def draw_reflect(d):
    d.rounded_rectangle([110, 830, 970, 1290], radius=26,
                        fill=(238, 249, 255, 225), outline=(150, 190, 215, 220), width=5)
    for i in range(34):
        x = 140 + (i * 97) % 800
        y = 870 + (i * 163) % 370
        r = 5 + (i % 3) * 3
        d.ellipse([x - r, y - r, x + r, y + r],
                  fill=(255, 255, 255, 210), outline=(120, 170, 205, 200), width=2)
    arrow(d, (250, 500), (520, 820), (255, 230, 90, 240), width=10, head=24)
    colors = [(220, 70, 60), (240, 145, 45), (240, 220, 75),
              (80, 200, 115), (60, 135, 235), (135, 90, 215)]
    for i, c in enumerate(colors):
        x = 380 + i * 100
        arrow(d, (x, 820), (x - 60 + i * 24, 520), c + (245,), width=9, head=20)
    d.text((110, 1330), "all colors", font=font(38, "Bold"), fill=(20, 70, 110, 240))


def draw_absorb(d):
    d.rounded_rectangle([110, 520, 970, 1300], radius=26,
                        fill=(28, 95, 155, 235), outline=(160, 210, 240, 200), width=5)
    for y in range(600, 1280, 92):
        d.line([(120, y), (960, y)], fill=(190, 225, 250, 55), width=4)
    pts = [(220, 520), (360, 700), (260, 880), (420, 1060), (340, 1240)]
    for i in range(len(pts) - 1):
        seg = i / (len(pts) - 1)
        c = (int(235 - 150 * seg), int(110 - 50 * seg), int(60 - 10 * seg), int(245 - 200 * seg))
        arrow(d, pts[i], pts[i + 1], c, width=12, head=22)
    path = [(790, 1240), (680, 1070), (810, 900), (700, 730), (790, 560)]
    for i in range(len(path) - 1):
        arrow(d, path[i], path[i + 1], (95, 190, 255, 245), width=12, head=22)
    d.text((150, 1340), "red absorbed", font=font(36, "Bold"), fill=(235, 220, 210, 245))
    d.text((690, 1340), "blue back", font=font(36, "Bold"), fill=(150, 215, 255, 250))


def draw_summary(d):
    d.rounded_rectangle([110, 520, 970, 1300], radius=26,
                        fill=(45, 120, 175, 225), outline=(180, 220, 245, 200), width=5)
    arrow(d, (250, 540), (430, 760), (255, 245, 190, 235), width=10, head=22)
    pts = [(430, 760), (300, 920), (620, 1040), (470, 1190), (820, 1270)]
    for i in range(len(pts) - 1):
        arrow(d, pts[i], pts[i + 1], (120, 205, 255, 245), width=10, head=20)
    for x, y in [(230, 620), (760, 620), (250, 1120), (830, 900)]:
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(255, 255, 255, 190))
    d.text((150, 1340), "bubbles", font=font(36, "Bold"), fill=(235, 248, 255, 245))
    d.text((510, 1340), "path", font=font(36, "Bold"), fill=(235, 248, 255, 245))
    d.text((790, 1340), "share unknown", font=font(32, "Regular"), fill=(205, 230, 255, 235))


def draw_scene_image(scene, path):
    palettes = {
        "snow": ((228, 242, 252), (150, 195, 225)),
        "bubbles": ((215, 238, 250), (70, 140, 190)),
        "reflect": ((205, 232, 248), (55, 125, 180)),
        "absorb": ((15, 70, 125), (3, 28, 70)),
        "summary": ((120, 185, 225), (10, 60, 115)),
    }
    top, bottom = palettes[scene["kind"]]
    img = bg_gradient(top, bottom)
    d = ImageDraw.Draw(img, "RGBA")
    {"snow": draw_snow, "bubbles": draw_bubbles, "reflect": draw_reflect,
     "absorb": draw_absorb, "summary": draw_summary}[scene["kind"]](d)

    d.rounded_rectangle([70, 110, W - 70, 430], radius=36, fill=(2, 18, 45, 205))
    d.text((110, 150), scene["big"], font=font(76, "Bold"), fill=(255, 255, 255, 255))
    d.text((110, 270), scene["sub"], font=font(42, "Regular"), fill=(205, 230, 255, 255))
    d.text((110, 350), scene["src"], font=font(32, "Regular"), fill=(160, 200, 240, 255))
    d.rectangle([0, 1400, W, 1660], fill=(0, 10, 30, 215))
    y = 1440
    for line in scene["captions"][:2]:
        f = font(58, "Medium")
        box = d.textbbox((0, 0), line, font=f)
        x = (W - (box[2] - box[0])) / 2 - box[0]
        d.text((x, y), line, font=f, fill=(255, 255, 255, 255))
        y += 72
    d.text((70, 1875), "THE DETOUR LAB", font=font(32, "Regular"), fill=(255, 255, 255, 255))
    img.save(path)


def load_existing_audio():
    """Reuse the shipped narration and timings; the rebuild changes only visuals/BGM."""
    audio = OUT / "iceberg_narration.wav"
    meta_path = OUT / "iceberg_scene_starts.json"
    if not (audio.exists() and meta_path.exists()):
        return None
    meta = json.loads(meta_path.read_text(encoding="utf8"))
    starts = meta["scene_starts"]
    if len(starts) != len(SCENES):
        return None
    with wave.open(str(audio), "rb") as wf:
        duration = wf.getnframes() / wf.getframerate()
    if abs(duration - meta["audio_duration"]) > 0.01:
        return None
    return audio, starts, duration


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
        wav = OUT / f"iceberg_scene{i}.wav"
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
    audio = OUT / "iceberg_narration.wav"
    with wave.open(str(audio), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(frames))
    with wave.open(str(audio), "rb") as wf:
        duration = wf.getnframes() / wf.getframerate()
    (OUT / "iceberg_scene_starts.json").write_text(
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
    (OUT / "iceberg.srt").write_text("\n".join(lines), encoding="utf8")


def build():
    audio, starts, duration = load_existing_audio() or make_audio()
    make_srt(starts, duration)
    ends = list(starts[1:]) + [duration]
    lines = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"iceberg_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        lines += [f"file '{img}'", f"duration {ends[i] - starts[i]:.3f}"]
    last_img = OUT / "iceberg_overlay5.png"
    lines.append(f"file '{last_img}'")
    (OUT / "iceberg_list.txt").write_text("\n".join(lines), encoding="utf8")

    bgm = ROOT / "assets" / "bgm_maou" / "maou_bgm_piano12.mp3"
    final = OUT / "iceberg_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "iceberg_list.txt"),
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
    print("VIDEO", final)
    print("AUDIO", audio)
    print("SCENE_STARTS", starts)
    print("DURATION", duration)


if __name__ == "__main__":
    build()
