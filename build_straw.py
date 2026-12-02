"""Build the Short: a straw looks bent in water, but is not bent.

Narration: local Kokoro-82M `af_heart`, synthesized per scene (no cloud TTS).
Visuals: purpose-drawn Pillow diagram frames made for this video. No FreeVideo,
no AI-generated imagery, no real footage and no photo are reused. Music:
魔王魂 "Piano 12" at 0.06 volume; the music is not synthetic.

Sources opened and read directly with `read` on 2026-11-28:
  Oregon State University, Learning Introductory Physics with Activities,
      "Section 11.5 Refraction" — https://lipa.physics.oregonstate.edu/sec_refraction.html
  OpenStax, University Physics Volume 3, "1.3 Refraction"
      https://openstax.org/books/university-physics-volume-3/pages/1-3-refraction
  The Exploratorium, "Disappearing Glass Rods" (Science Snack)
      https://www.exploratorium.edu/snacks/disappearing-glass-rods
We did not check the original paper. Script: out_en/straw_script.md
The Exploratorium page is a museum activity about glass in oil; it is used only
for general boundary behavior (part reflected, part refracted), not for a
straw-specific measurement. Two more pages returned 404 and were not used:
https://www.exploratorium.edu/snacks/bent-stick
https://openstax.org/books/university-physics-volume-3/pages/1-4-refraction
Review fix (2026-11-28): the apparent underwater straw is drawn raised and
laterally offset, never deeper; the solid ray kinks at the water-air surface
and the dashed line is only the apparent-path guide. Narration is unchanged;
existing scene WAVs are reused so all timings stay byte-for-byte identical.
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
    {"narr": "The straw looks bent but is not bent.",
     "big": "Straw looks bent", "sub": "But is not bent", "src": "Common belief",
     "kind": "straw", "captions": ["Straw looks bent", "But it is not bent"]},
    {"narr": "Oregon State University and OpenStax point to refraction at the water-air surface.",
     "big": "Look at refraction", "sub": "Water-air surface",
     "src": "Source: Oregon State / OpenStax",
     "kind": "direction", "captions": ["Refraction", "Oregon State / OpenStax"]},
    {"narr": "Oregon State University says light changes speed between substances. That bends the ray from the straw.",
     "big": "Speed changes", "sub": "Ray bends — Oregon State",
     "src": "Source: Oregon State University", "kind": "speed",
     "captions": ["Speed changes", "Ray bends — Oregon State"]},
    {"narr": "OpenStax says light leaving water changes direction. Its fish-tank example shows one fish in two places.",
     "big": "Light changes path", "sub": "Two places — OpenStax",
     "src": "Source: OpenStax", "kind": "turn",
     "captions": ["Light turns", "Appears in two places — OpenStax"]},
    {"narr": "The Exploratorium says some light reflects at a boundary. The rest refracts.",
     "big": "Some reflected", "sub": "Rest refracts — Exploratorium",
     "src": "Source: The Exploratorium", "kind": "boundary",
     "captions": ["Some reflected", "Rest refracts — Exploratorium"]},
    {"narr": "We can say light bends at the surface. The exact shift is not in our checked sources. The straw looks bent but is not bent.",
     "big": "What we cannot say", "sub": "Original paper: not checked",
     "src": "Source: Oregon State / OpenStax / Exploratorium", "kind": "summary",
     "captions": ["Can say: light bends", "Shift: not in sources"]},
]

FINAL_CARD = {
    "big": "Straw looks bent", "sub": "But is not bent",
    "src": "Source: Oregon State / OpenStax / Exploratorium",
    "kind": "final", "captions": ["Straw looks bent", "But it is not bent"],
}


def font(size, variation):
    f = ImageFont.truetype("C:/Windows/Fonts/NotoSansJP-VF.ttf", size)
    f.set_variation_by_name(variation)
    return f


def fit_text(d, text, x, y, size, variation, fill, max_w, center=False):
    """Draw a single line, shrinking only when it would leave the panel."""
    width = 0
    box = (0, 0, 0, 0)
    while size > 28:
        f = font(size, variation)
        box = d.textbbox((0, 0), text, font=f)
        width = box[2] - box[0]
        if width <= max_w:
            break
        size -= 4
    if center:
        x = (W - width) / 2 - box[0]
    d.text((x, y), text, font=f, fill=fill)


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


def dashed(d, p1, p2, color, width=5, step=26):
    length = math.dist(p1, p2)
    if length == 0:
        return
    ux, uy = (p2[0] - p1[0]) / length, (p2[1] - p1[1]) / length
    t = 0.0
    while t < length:
        a = (p1[0] + ux * t, p1[1] + uy * t)
        b = (p1[0] + ux * min(t + step * 0.55, length),
             p1[1] + uy * min(t + step * 0.55, length))
        d.line([a, b], fill=color, width=width)
        t += step


def glass_outline(d, top=700, bottom=1300):
    d.rounded_rectangle([150, top, 930, bottom], radius=26,
                        fill=(70, 165, 215, 55), outline=(225, 248, 255, 230), width=7)
    d.line([(155, top), (925, top)], fill=(190, 235, 255, 220), width=6)


def draw_straw(d):
    """Straight straw: the underwater part appears raised, not deeper."""
    glass_outline(d)
    d.line([(490, 480), (490, 1230)], fill=(255, 255, 255, 245), width=22)
    d.line([(490, 700), (490, 1230)], fill=(255, 242, 190, 235), width=22)
    dashed(d, (490, 700), (650, 1040), (255, 232, 150, 235), width=9)
    d.ellipse([(470, 460), (510, 500)], fill=(255, 255, 255, 245))
    fit_text(d, "straight", 540, 540, 34, "Regular", (255, 245, 210, 245), 280)
    fit_text(d, "looks raised", 640, 1070, 32, "Regular", (255, 232, 150, 245), 300)




def draw_direction(d):
    """Solid ray kinks at the surface; dashed line is the apparent-path guide."""
    glass_outline(d, top=730)
    d.line([(340, 500), (340, 1120)], fill=(255, 255, 255, 235), width=20)
    arrow(d, (340, 1120), (610, 730), (255, 240, 170, 240), width=8)
    arrow(d, (610, 730), (940, 600), (255, 240, 170, 240), width=8)
    dashed(d, (610, 730), (340, 836), (190, 230, 255, 225), width=6)
    d.ellipse([(920, 570), (980, 630)], outline=(235, 250, 255, 245), width=6)
    d.ellipse([(942, 592), (958, 608)], fill=(235, 250, 255, 245))
    fit_text(d, "kink", 690, 600, 30, "Regular", (255, 240, 190, 245), 160)
    fit_text(d, "apparent path", 110, 790, 30, "Regular", (190, 230, 255, 245), 280)
    fit_text(d, "surface", 680, 760, 32, "Regular", (220, 245, 255, 245), 220)
    d.rounded_rectangle([110, 1320, 500, 1375], radius=16, fill=(6, 32, 70, 210))
    d.rounded_rectangle([580, 1320, 970, 1375], radius=16, fill=(6, 32, 70, 210))
    fit_text(d, "Oregon State", 135, 1327, 32, "Medium", (235, 248, 255, 245), 340)
    fit_text(d, "OpenStax", 740, 1327, 32, "Medium", (235, 248, 255, 245), 210)




def draw_speed(d):
    """A kinked ray crossing from water into air at a speed change."""
    d.rectangle([110, 640, 970, 940], fill=(12, 80, 140, 130))
    d.rectangle([110, 940, 970, 1240], fill=(30, 150, 205, 130))
    d.line([(110, 940), (970, 940)], fill=(235, 250, 255, 235), width=7)
    arrow(d, (260, 1160), (530, 940), (255, 240, 170, 245), width=9)
    arrow(d, (530, 940), (900, 760), (255, 240, 170, 245), width=9)
    dashed(d, (530, 940), (800, 720), (185, 225, 255, 200), width=5)
    fit_text(d, "air", 130, 660, 36, "Bold", (225, 245, 255, 245), 160)
    fit_text(d, "water", 130, 1170, 36, "Bold", (225, 245, 255, 245), 220)
    fit_text(d, "speed changes", 570, 1020, 34, "Regular", (255, 240, 190, 245), 360)




def draw_turn(d):
    """OpenStax fish-tank geometry: the back-traced ray gives a shallower image."""
    d.rectangle([110, 830, 970, 1290], fill=(22, 105, 165, 140))
    d.line([(110, 830), (970, 830)], fill=(235, 250, 255, 235), width=7)
    d.ellipse([(225, 1135), (275, 1185)], fill=(255, 255, 255, 245))
    arrow(d, (250, 1160), (560, 830), (255, 238, 165, 245), width=9)
    arrow(d, (560, 830), (930, 570), (255, 238, 165, 245), width=9)
    dashed(d, (560, 830), (250, 1048), (190, 230, 255, 220), width=6)
    d.ellipse([(225, 1023), (275, 1073)], outline=(190, 230, 255, 235), width=6)
    d.ellipse([(900, 540), (960, 600)], outline=(235, 250, 255, 245), width=6)
    fit_text(d, "real", 120, 1200, 32, "Regular", (255, 255, 255, 245), 160)
    fit_text(d, "shallower", 120, 940, 30, "Regular", (190, 230, 255, 245), 240)
    fit_text(d, "one object", 120, 1310, 32, "Regular", (225, 245, 255, 245), 260)
    fit_text(d, "two places", 700, 1310, 32, "Regular", (225, 245, 255, 245), 260)




def draw_boundary(d):
    """At a boundary part of the light reflects; the rest refracts."""
    d.line([(540, 560), (540, 1300)], fill=(235, 250, 255, 235), width=9)
    arrow(d, (120, 860), (530, 860), (255, 255, 255, 240), width=9)
    arrow(d, (530, 860), (170, 640), (255, 228, 150, 240), width=8)
    arrow(d, (550, 860), (950, 1060), (170, 230, 255, 240), width=8)
    fit_text(d, "incoming", 120, 900, 32, "Regular", (235, 250, 255, 245), 250)
    fit_text(d, "reflected", 170, 580, 32, "Regular", (255, 232, 160, 245), 260)
    fit_text(d, "refracted", 710, 1080, 32, "Regular", (190, 230, 255, 245), 260)


def draw_summary(d):
    """Can say / not in sources split with a source-document icon."""
    d.rounded_rectangle([110, 590, 510, 1220], radius=28,
                        fill=(8, 50, 100, 220), outline=(180, 230, 255, 235), width=5)
    d.rounded_rectangle([570, 590, 970, 1220], radius=28,
                        fill=(12, 32, 70, 220), outline=(150, 190, 230, 220), width=5)
    fit_text(d, "Can say", 150, 640, 42, "Bold", (255, 255, 255, 255), 320)
    fit_text(d, "Not in sources", 610, 640, 42, "Bold", (215, 235, 255, 255), 340)
    fit_text(d, "light bends", 150, 760, 38, "Medium", (255, 240, 190, 255), 320)
    fit_text(d, "exact shift", 610, 760, 38, "Medium", (200, 225, 250, 255), 320)
    d.rounded_rectangle([650, 900, 890, 1120], radius=14,
                        fill=(225, 240, 255, 45), outline=(185, 215, 245, 225), width=5)
    for y in (950, 995, 1040):
        d.line([(690, y), (850, y)], fill=(185, 215, 245, 215), width=6)
    fit_text(d, "not checked", 665, 1130, 30, "Regular", (190, 220, 250, 245), 240)


def draw_final(d):
    """Closing card: the corrected shallower apparent straw, no new claim."""
    glass_outline(d, top=760, bottom=1320)
    d.line([(500, 540), (500, 1260)], fill=(255, 255, 255, 245), width=22)
    d.line([(500, 760), (500, 1260)], fill=(255, 242, 190, 235), width=22)
    dashed(d, (500, 760), (640, 1040), (255, 232, 150, 235), width=9)
    fit_text(d, "looks raised", 660, 870, 34, "Regular", (255, 240, 190, 245), 280)




def draw_scene_image(scene, path):
    palettes = {
        "straw": ((150, 205, 235), (6, 30, 70)),
        "direction": ((18, 75, 125), (4, 22, 58)),
        "speed": ((16, 70, 120), (4, 24, 62)),
        "turn": ((130, 195, 230), (6, 32, 72)),
        "boundary": ((18, 70, 120), (4, 26, 66)),
        "summary": ((105, 180, 225), (8, 35, 80)),
        "final": ((150, 205, 235), (6, 30, 70)),
    }
    top, bottom = palettes[scene["kind"]]
    img = bg_gradient(top, bottom)
    d = ImageDraw.Draw(img, "RGBA")
    {"straw": draw_straw, "direction": draw_direction, "speed": draw_speed,
     "turn": draw_turn, "boundary": draw_boundary, "summary": draw_summary,
     "final": draw_final}[scene["kind"]](d)

    d.rounded_rectangle([70, 110, W - 70, 450], radius=36, fill=(2, 18, 45, 205))
    fit_text(d, scene["big"], 110, 155, 72, "Bold", (255, 255, 255, 255), 880)
    fit_text(d, scene["sub"], 110, 275, 40, "Regular", (205, 230, 255, 255), 880)
    fit_text(d, scene["src"], 110, 355, 30, "Regular", (160, 200, 240, 255), 880)
    d.rectangle([0, 1400, W, 1660], fill=(0, 10, 30, 215))
    y = 1440
    for line in scene["captions"][:2]:
        fit_text(d, line, 0, y, 56, "Medium", (255, 255, 255, 255), 1000, center=True)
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
        wav = OUT / f"straw_scene{i}.wav"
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
    audio = OUT / "straw_narration.wav"
    with wave.open(str(audio), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(frames))
    with wave.open(str(audio), "rb") as wf:
        duration = wf.getnframes() / wf.getframerate()
    (OUT / "straw_scene_starts.json").write_text(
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
    (OUT / "straw.srt").write_text("\n".join(lines), encoding="utf8")


def build():
    audio, starts, duration = make_audio()
    make_srt(starts, duration)
    ends = list(starts[1:]) + [duration]
    final_card_at = starts[-1] + min(4.5, (ends[-1] - starts[-1]) * 0.5)
    assert starts[-1] < final_card_at < duration
    final_card = OUT / "straw_overlay_final.png"
    draw_scene_image(FINAL_CARD, final_card)
    lines = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"straw_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        if i + 1 < len(SCENES):
            lines += [f"file '{img}'", f"duration {ends[i] - starts[i]:.3f}"]
        else:
            lines += [f"file '{img}'", f"duration {final_card_at - starts[i]:.3f}",
                      f"file '{final_card}'", f"duration {ends[i] - final_card_at:.3f}"]
    lines.append(f"file '{final_card}'")
    (OUT / "straw_list.txt").write_text("\n".join(lines), encoding="utf8")

    bgm = ROOT / "assets" / "bgm_maou" / "maou_bgm_piano12.mp3"
    final = OUT / "straw_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "straw_list.txt"),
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
    print("FINAL_CARD_AT", final_card_at)


if __name__ == "__main__":
    build()
