"""Build the Short: stars twinkle because moving air bends their light.

Narration: local Kokoro-82M ``af_heart``. Background: frames extracted from one
AI-generated FreeVideo / MiniMax H3 night-sky clip in ``assets/ai_star_twinkle/``.
Heading/source cards, arrows, labels, the can-say split and two-line keyword
captions are overlays on those AI frames; no vector artwork, hand-drawn scenery,
photo, stock image or real footage is the background. Music: 魔王魂 "Piano 12"
at 0.06 volume, not synthetic.

Sources opened directly with ``read`` on 2026-11-29:
  University of Virginia, ASTR 5110 lecture notes, "Observing Through Earth's
    Atmosphere: Turbulence and Seeing"
      https://srmastro.uvacreate.virginia.edu/astr511/lectures/atmos1/turbulence.html
  NASA APOD, "Firing Lasers to Tame the Sky" (2021-02-10)
      https://science.nasa.gov/image-article/apod-2021-february-10-firing-lasers-to-tame-the-sky
  Optical Society of America / Florida State University, "Why do the Stars Twinkle?"
      https://osa.magnet.fsu.edu/tutorials/starstwinkle.html
  NASA APOD, "Why Stars Twinkle" (2000-07-25) -- corroboration only
      https://science.nasa.gov/image-article/apod-2000-july-25-why-stars-twinkle

Script: out_en/star_twinkle_script.md
Target slot: 2027-01-06 21:30 JST. This build does not upload or schedule.

Optional background generation (run once, before build):
  PYTHONPATH=E:\\yt-shorts-kit python build_star_twinkle.py --generate-bg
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
AI_BG = ROOT / "assets" / "ai_star_twinkle"
FV_OUTPUT = Path(r"E:\FreeVideo\runtime\ComfyUI\output")
W, H, FPS = 1080, 1920, 24

MODEL = ROOT / "assets" / "tts" / "kokoro" / "kokoro-v1.0.int8.onnx"
VOICES = ROOT / "assets" / "tts" / "kokoro" / "voices-v1.0.bin"
VOICE_NAME = "af_heart"
LANG = "en-us"
SPEED = 0.88
OPENING_SPEED = 0.96  # only the re-synthesized opening scene
OPENING_SPAN = 8.394666666666666  # original scene-1 wav duration; timeline unchanged
FRAME_TIMES = [0.2, 0.7, 1.2, 1.7, 2.2, 2.7, 3.2]
# Third retry uses the smallest one-pass profile: 320x576, 4 s, 4 steps.
AI_SEED = 20261130
AI_PROMPT = (
    "vertical 9:16 cinematic star field, many small sharp point-like stars scattered "
    "across a deep blue-black night sky, faint milky way haze, subtle gentle twinkling, "
    "calm still camera, no Moon, no planet, no horizon, no people, no text, no letters, "
    "no watermark, no logos, no buildings"
)

SCENES = [
    {"narr": "The star itself does not flicker; University of Virginia notes air's refractive index, one point zero zero zero three.",
     "big": "Not the star", "sub": "At sea level: 1.0003 — UVA",
     "src": "Source: University of Virginia",
     "kind": "hook", "captions": ["Not the star", "Air index: 1.0003"]},
    {"narr": "NASA says pockets of slightly off-temperature air, in constant motion, distort the light paths from distant stars.",
     "big": "Moving air", "sub": "Light path bends — NASA",
     "src": "Source: NASA APOD",
     "kind": "air", "captions": ["Moving air", "NASA: bent paths"]},
    {"narr": "Florida State University's optics tutorial says hot and cold air bend light differently, shifting both path and brightness.",
     "big": "Hot / cold air", "sub": "Path + brightness shift",
     "src": "Source: Florida State / OSA",
     "kind": "hotcold", "captions": ["Hot / cold air", "Path + brightness"]},
    {"narr": "Above the atmosphere, the tutorial says, that same star shines steadily.",
     "big": "Above the air", "sub": "Steady starlight — FSU",
     "src": "Source: Florida State / OSA",
     "kind": "space", "captions": ["Above the air", "Starlight steady"]},
    {"narr": "We can say air bends light. Star changes are not in our sources. We did not check the original paper.",
     "big": "What we can say", "sub": "What is not in sources",
     "src": "Original paper: not checked",
     "kind": "split", "captions": ["Air bends light", "Star changes: not in sources"]},
    {"narr": "Stars seem to flicker. The air moves, the star stays.",
     "big": "Air moves", "sub": "Stars seem to flicker",
     "src": "Source: NASA / FSU / UVA",
     "kind": "final", "captions": ["Air moves", "Stars seem to flicker"]},
]
FINAL_CARD = dict(SCENES[-1], sub="Original paper: not checked",
                  src="Source: NASA / FSU / UVA")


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


def marker(d, x, y, r=7, color=(255, 255, 255, 245)):
    """Small annotation marker over a star in the AI frame, not a background."""
    d.ellipse([x - r, y - r, x + r, y + r], fill=color)
    d.line([(x - r * 3, y), (x + r * 3, y)], fill=color, width=3)
    d.line([(x, y - r * 3), (x, y + r * 3)], fill=color, width=3)


def draw_hook(d):
    marker(d, 150, 520, 9)
    marker(d, 910, 545, 8)
    arrow(d, (185, 535), (455, 535), (255, 235, 160, 235), 10, 22)
    d.rounded_rectangle([465, 465, 880, 610], radius=24, fill=(4, 24, 52, 225))
    fit_text(d, "Air 1.0003", 485, 495, 46, "Bold", (255, 240, 185, 255), 360, center=True)
    fit_text(d, "star: steady", 80, 560, 34, "Regular", (210, 235, 255, 245), 260, center=True)


def draw_air(d):
    marker(d, 150, 540, 8)
    d.line([(180, 560), (320, 600), (460, 555), (600, 615), (740, 575)],
           fill=(255, 205, 120, 235), width=9)
    arrow(d, (740, 575), (860, 650), (255, 205, 120, 235), 12, 24)
    for x, y in [(300, 1330), (480, 1360), (660, 1330)]:
        d.ellipse([x - 18, y - 12, x + 18, y + 12], outline=(150, 215, 255, 215), width=6)
    fit_text(d, "air pockets", 380, 1290, 34, "Regular", (190, 230, 255, 245), 380, center=True)
    fit_text(d, "path bends", 700, 465, 34, "Medium", (255, 225, 170, 245), 300, center=True)


def draw_hotcold(d):
    d.rounded_rectangle([100, 800, 480, 1160], radius=28, fill=(12, 48, 92, 225))
    d.rounded_rectangle([600, 800, 980, 1160], radius=28, fill=(88, 46, 58, 225))
    fit_text(d, "cold air", 120, 840, 44, "Bold", (210, 240, 255, 255), 340, center=True)
    fit_text(d, "hot air", 620, 840, 44, "Bold", (255, 220, 200, 255), 340, center=True)
    arrow(d, (270, 930), (340, 1080), (150, 215, 255, 245), 12, 24)
    arrow(d, (760, 930), (820, 1080), (255, 180, 145, 245), 12, 24)
    fit_text(d, "bend A", 220, 1100, 34, "Medium", (220, 240, 255, 245), 280, center=True)
    fit_text(d, "bend B", 710, 1100, 34, "Medium", (255, 225, 205, 245), 280, center=True)
    arrow(d, (490, 990), (590, 990), (255, 205, 120, 235), 12, 24)


def draw_space(d):
    marker(d, 150, 540, 12)
    arrow(d, (150, 720), (150, 620), (150, 220, 255, 235), 14, 28)
    d.rounded_rectangle([250, 465, 830, 610], radius=24, fill=(4, 24, 52, 225))
    fit_text(d, "above the air: steady", 270, 495, 44, "Bold", (220, 245, 255, 255), 560, center=True)


def draw_split(d):
    d.rounded_rectangle([90, 760, 500, 1200], radius=28, fill=(10, 60, 90, 225))
    d.rounded_rectangle([580, 760, 990, 1200], radius=28, fill=(55, 30, 55, 225))
    fit_text(d, "We can say", 120, 820, 46, "Bold", (220, 245, 255, 255), 350)
    fit_text(d, "air bends", 120, 920, 38, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "starlight", 120, 1000, 38, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "Not in sources", 610, 820, 44, "Bold", (255, 225, 210, 255), 350)
    fit_text(d, "a star changing", 610, 920, 36, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "its own light", 610, 1000, 36, "Medium", (255, 255, 255, 245), 350)


def draw_final(d):
    marker(d, 150, 540, 10)
    marker(d, 910, 565, 9)
    arrow(d, (200, 620), (370, 575), (150, 220, 255, 235), 14, 28)
    fit_text(d, "air moves", 260, 630, 38, "Medium", (200, 235, 255, 245), 330, center=True)


DRAW = {"hook": draw_hook, "air": draw_air, "hotcold": draw_hotcold,
        "space": draw_space, "split": draw_split, "final": draw_final}


def draw_scene_image(scene, path):
    idx = {"hook": 1, "air": 2, "hotcold": 3, "space": 4,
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
        wav = OUT / f"star_twinkle_scene{i}.wav"
        if not wav.exists():
            if i == 1:
                fit_opening()
            else:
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
    audio = OUT / "star_twinkle_narration.wav"
    with wave.open(str(audio), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(frames))
    with wave.open(str(audio), "rb") as wf:
        duration = wf.getnframes() / wf.getframerate()
    (OUT / "star_twinkle_scene_starts.json").write_text(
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
    (OUT / "star_twinkle.srt").write_text("\n".join(lines), encoding="utf8")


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
    """Queue exactly one low-memory FreeVideo star-field clip; no substitute."""
    sys.path.insert(0, r"E:\yt-shorts-kit")
    from ytkit import freevideo
    AI_BG.mkdir(parents=True, exist_ok=True)
    running, pending = freevideo.queue_state()
    print("QUEUE_BEFORE", running, pending)
    if running or pending:
        raise RuntimeError(
            f"FreeVideo queue busy ({running} running, {pending} pending); "
            "no job submitted and no Moon-clip reuse is permitted"
        )
    graph = freevideo.graph(AI_PROMPT, 320, 576, 4.0, seed=AI_SEED + 1,
                            quality="fastest", base_steps=4)
    response = freevideo.post("/prompt", {"prompt": graph}, timeout=90)
    pid = response.get("prompt_id")
    if not pid:
        raise RuntimeError(f"FreeVideo did not return a prompt id: {response}")
    print("PROMPT_ID", pid)
    entry, status = freevideo.wait(pid, limit=1800, poll=15)
    if entry is None:
        raise RuntimeError(
            f"FreeVideo generation failed: {status}. No substitute background will be used."
        )
    clip = freevideo.video_of(entry, output_root=FV_OUTPUT)
    if clip is None or not Path(clip).exists():
        raise RuntimeError(
            f"FreeVideo produced no mp4: status={status}, outputs={entry.get('outputs')}"
        )
    dest = AI_BG / "star_twinkle_clip.mp4"
    shutil.copyfile(clip, dest)
    extract_frames(dest)
    print("BACKGROUND_NEW", dest)
    print("STATUS", status)
def fit_opening():
    """Re-synthesize scene 1 only and fit it to its original span."""
    import numpy as np
    import soundfile as sf
    from kokoro_onnx import Kokoro
    samples, sr = Kokoro(str(MODEL), str(VOICES)).create(
        SCENES[0]["narr"], voice=VOICE_NAME, lang=LANG, speed=OPENING_SPEED
    )
    y = np.asarray(samples).reshape(-1)
    nz = np.where(np.abs(y) > 0.01)[0]
    y = y[nz[0]:nz[-1] + 1]
    target = int(round(OPENING_SPAN * sr))
    if len(y) > target:
        raise RuntimeError(f"opening speech {len(y) / sr:.3f}s exceeds span {OPENING_SPAN:.3f}s")
    y = np.pad(y, (0, target - len(y)))
    wav = OUT / "star_twinkle_scene1.wav"
    sf.write(str(wav), y, sr, subtype="PCM_16")
    print("OPENING_FIT", wav, round(len(y) / sr, 6))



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
    final_card = OUT / "star_twinkle_overlay7.png"
    final_card_scene = dict(FINAL_CARD, kind="finalcard")
    draw_scene_image(final_card_scene, final_card)
    lines = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"star_twinkle_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        if i + 1 < len(SCENES):
            lines += [f"file '{img}'", f"duration {ends[i] - starts[i]:.3f}"]
        else:
            lines += [f"file '{img}'", f"duration {final_at - starts[i]:.3f}",
                      f"file '{final_card}'", f"duration {ends[i] - final_at:.3f}"]
    lines.append(f"file '{final_card}'")
    (OUT / "star_twinkle_list.txt").write_text("\n".join(lines), encoding="utf8")

    bgm = ROOT / "assets" / "bgm_maou" / "maou_bgm_piano12.mp3"
    final = OUT / "star_twinkle_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "star_twinkle_list.txt"),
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
    if "--fit-opening" in sys.argv:
        fit_opening()
    elif "--generate-bg" in sys.argv:
        generate_background()
    else:
        build()
