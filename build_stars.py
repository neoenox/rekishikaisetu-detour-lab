"""Build the Short: stars hidden in the daytime.

Narration: local Kokoro-82M `af_heart`, synthesized per scene (no cloud TTS).
Visuals: purpose-drawn Pillow diagram frames made for this video. No FreeVideo,
no AI-generated imagery, no real footage and no photo are reused. Music:
魔王魂 "Piano 12" at 0.06 volume; the music is not synthetic.

Sources re-opened directly with `read` on 2026-11-28; all five quotes confirmed:
  NASA (APOD) https://science.nasa.gov/image-article/apod-2000-november-06-heaven-on-earth/
  NASA (APOD) https://science.nasa.gov/image-article/apod-2000-july-25-why-stars-twinkle/
  NASA Night Sky Network https://science.nasa.gov/solar-system/skywatching/night-sky-network/augusts-night-sky-notes-the-great-rift/
  NASA Night Sky Network https://science.nasa.gov/solar-system/skywatching/night-sky-network/weird-ways-to-observe-the-moon/
  Astronomical Society of the Pacific (hosted by NASA JPL Night Sky Network)
      https://nightsky.jpl.nasa.gov/media/documents/resources/BigAstronomyBLVManual2023.pdf
No source URL failed on 2026-11-28. Failed URLs from the earlier research pass
are recorded in out_en/stars_script.md and are not used here.
Script: out_en/stars_script.md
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
    {"narr": "Stars appear at night. At noon, only the Sun and a blue sky.",
     "big": "Stars at night", "sub": "One Sun at noon", "src": "Observation",
     "kind": "split", "captions": ["Stars at night", "One Sun at noon"]},
    {"narr": "NASA says at sunrise, night-sky objects grow less bright than scattered sunlight. They fade from view.",
     "big": "Scattered sunlight", "sub": "Night sky fades", "src": "Source: NASA",
     "kind": "sunrise", "captions": ["Scattered sunlight — NASA", "Night sky fades"]},
    {"narr": "NASA says to our eyes, stars are tiny points of light. A bright daytime background hides them.",
     "big": "Stars: points", "sub": "Lost in bright sky", "src": "Source: NASA",
     "kind": "points", "captions": ["Stars: points of light — NASA", "Lost in bright sky"]},
    {"narr": "NASA says dark adaptation takes time; bright light ruins night vision. The daytime sky outshines the stars.",
     "big": "Dark adaptation", "sub": "Bright light spoils it", "src": "Source: NASA",
     "kind": "adapt", "captions": ["Dark adaptation — NASA", "Sky outshines stars"]},
    {"narr": "We can say light hides stars. How many at twilight, we cannot say yet. Night: stars. Day: one.",
     "big": "What we cannot say", "sub": "Original paper: not checked", "src": "Source: NASA",
     "kind": "summary", "captions": ["Twilight count: cannot say yet", "Night: stars. Day: one."]},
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


def small_star(d, x, y, r, color=(255, 255, 255, 230)):
    d.ellipse([x - r, y - r, x + r, y + r], fill=color)
    d.line([(x - r * 3, y), (x + r * 3, y)], fill=color, width=2)
    d.line([(x, y - r * 3), (x, y + r * 3)], fill=color, width=2)


def sun(d, cx, cy, r, color=(255, 232, 120, 245)):
    for k in range(12):
        a = k * math.pi / 6
        p1 = (cx + int(r * 1.25 * math.cos(a)), cy + int(r * 1.25 * math.sin(a)))
        p2 = (cx + int(r * 1.75 * math.cos(a)), cy + int(r * 1.75 * math.sin(a)))
        d.line([p1, p2], fill=color, width=7)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)


def draw_split(d):
    d.rectangle([0, 470, W // 2, 1360], fill=(6, 20, 55, 255))
    d.rectangle([W // 2, 470, W, 1360], fill=(110, 185, 235, 255))
    positions = [(120, 580, 4), (310, 660, 3), (450, 540, 5), (200, 900, 4),
                 (390, 1020, 3), (90, 1150, 5), (470, 1210, 4)]
    for x, y, r in positions:
        small_star(d, x, y, r)
    sun(d, 800, 820, 95)
    d.line([(0, 1360), (W, 1360)], fill=(12, 65, 105, 255), width=8)
    d.text((125, 1280), "night", font=font(40, "Bold"), fill=(220, 235, 255, 240))
    d.text((830, 1280), "noon", font=font(40, "Bold"), fill=(20, 70, 110, 250))


def draw_sunrise(d):
    d.rectangle([0, 1250, W, 1360], fill=(18, 78, 120, 255))
    sun(d, 870, 690, 105)
    for i in range(9):
        y = 560 + i * 74
        arrow(d, (760, y), (110 + (i % 3) * 60, y + 130),
              (170, 215, 250, 95 + (i % 3) * 25), width=6, head=16)
    for i, (x, y) in enumerate([(140, 570), (300, 640), (430, 560), (180, 810),
                                (360, 870), (500, 760), (90, 990), (280, 1080)]):
        alpha = 70 + i * 12
        small_star(d, x, y, 3, (235, 245, 255, alpha))
    d.text((110, 1290), "scattered light", font=font(36, "Regular"),
           fill=(225, 240, 255, 245))


def draw_points(d):
    d.rounded_rectangle([100, 520, 600, 1300], radius=24,
                        fill=(8, 30, 70, 240), outline=(100, 155, 200, 220), width=4)
    d.rounded_rectangle([640, 520, 980, 1300], radius=24,
                        fill=(135, 195, 235, 235), outline=(225, 245, 255, 220), width=4)
    for x, y, r in [(180, 650, 4), (350, 760, 3), (480, 610, 5), (260, 940, 4),
                    (430, 1080, 3), (180, 1180, 4)]:
        small_star(d, x, y, r)
    for x, y, r in [(720, 650, 4), (860, 790, 3), (700, 1010, 5), (900, 1160, 4)]:
        small_star(d, x, y, r, (240, 248, 255, 95))
    arrow(d, (600, 900), (635, 900), (255, 255, 255, 235), width=9, head=22)
    d.text((150, 1330), "point of light", font=font(34, "Regular"),
           fill=(215, 235, 255, 245))
    d.text((700, 1330), "bright sky", font=font(34, "Regular"),
           fill=(15, 65, 105, 250))


def draw_adapt(d):
    d.ellipse([285, 690, 795, 1110], outline=(235, 248, 255, 245), width=9)
    d.ellipse([430, 760, 650, 1040], fill=(90, 165, 220, 235))
    d.ellipse([505, 835, 575, 965], fill=(8, 26, 58, 255))
    sun(d, 890, 610, 60)
    arrow(d, (860, 700), (770, 810), (255, 235, 130, 240), width=9, head=22)
    d.arc([790, 1050, 1030, 1290], 0, 360, fill=(220, 240, 255, 230), width=7)
    d.line([(910, 1168), (910, 1080)], fill=(220, 240, 255, 230), width=7)
    d.line([(910, 1168), (972, 1205)], fill=(220, 240, 255, 230), width=7)
    d.text((790, 1300), "time", font=font(36, "Regular"),
           fill=(220, 240, 255, 245))
    d.text((120, 1230), "bright light", font=font(36, "Regular"),
           fill=(255, 235, 160, 245))


def draw_summary(d):
    d.rectangle([90, 520, 530, 1300], fill=(8, 28, 65, 245))
    d.rectangle([550, 520, 990, 1300], fill=(120, 190, 235, 245))
    for x, y, r in [(150, 620, 4), (280, 700, 3), (430, 640, 5), (200, 860, 4),
                    (380, 960, 3), (150, 1100, 5), (450, 1170, 4)]:
        small_star(d, x, y, r)
    sun(d, 770, 760, 75)
    d.text((115, 1330), "can say: light", font=font(32, "Regular"),
           fill=(220, 240, 255, 245))
    d.text((590, 1330), "count unknown", font=font(32, "Regular"),
           fill=(18, 70, 110, 250))


def draw_scene_image(scene, path):
    palettes = {
        "split": ((25, 70, 125), (3, 20, 50)),
        "sunrise": ((150, 205, 240), (25, 90, 145)),
        "points": ((20, 70, 120), (4, 24, 60)),
        "adapt": ((20, 80, 135), (5, 28, 65)),
        "summary": ((110, 180, 225), (8, 35, 80)),
    }
    top, bottom = palettes[scene["kind"]]
    img = bg_gradient(top, bottom)
    d = ImageDraw.Draw(img, "RGBA")
    {"split": draw_split, "sunrise": draw_sunrise, "points": draw_points,
     "adapt": draw_adapt, "summary": draw_summary}[scene["kind"]](d)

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


def make_audio():
    wavs = []
    for i, scene in enumerate(SCENES, 1):
        wav = OUT / f"stars_scene{i}.wav"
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
    audio = OUT / "stars_narration.wav"
    with wave.open(str(audio), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(frames))
    with wave.open(str(audio), "rb") as wf:
        duration = wf.getnframes() / wf.getframerate()
    (OUT / "stars_scene_starts.json").write_text(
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
    (OUT / "stars.srt").write_text("\n".join(lines), encoding="utf8")


def build():
    audio, starts, duration = make_audio()
    make_srt(starts, duration)
    ends = list(starts[1:]) + [duration]
    lines = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"stars_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        lines += [f"file '{img}'", f"duration {ends[i] - starts[i]:.3f}"]
    last = OUT / "stars_overlay5.png"
    lines.append(f"file '{last}'")
    (OUT / "stars_list.txt").write_text("\n".join(lines), encoding="utf8")

    bgm = ROOT / "assets" / "bgm_maou" / "maou_bgm_piano12.mp3"
    final = OUT / "stars_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "stars_list.txt"),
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
