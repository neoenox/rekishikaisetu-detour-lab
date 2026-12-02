"""Build the Short: sound travels faster in water than in air.

Narration: local Kokoro-82M ``af_heart``. Background: frames from one
AI-generated FreeVideo / MiniMax H3 underwater clip in
``assets/ai_sound_in_water/``. Heading/source cards, arrows, labels, the
can-say split and two-line keyword captions are overlays on those AI frames;
no vector artwork, hand-drawn scenery, photo, stock image or real footage is
the background. Music: 魔王魂 "Piano 12" at 0.06 volume, not synthetic.

Sources opened directly with ``read`` on 2026-11-30:
  NOAA National Ocean Service, "How far does sound travel in the ocean?"
      https://oceanservice.noaa.gov/facts/sound.html
  UCLA Physics 5B, David Bauer, "Sound Waves"
      https://dbauer.physics.ucla.edu/5b/20-sound-waves/
  Boston University Physics 211, "Sound Waves"
      http://physics.bu.edu/~redner/211-sp06/class-oscillations/class18_sound.html

Script: out_en/sound_in_water_script.md
Target slot: 2027-01-13 21:30 JST. This build does not upload or schedule.

Optional background generation (run once, before build):
  PYTHONPATH=E:\\yt-shorts-kit python build_sound_in_water.py --generate-bg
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
AI_BG = ROOT / "assets" / "ai_sound_in_water"
FV_OUTPUT = Path(r"E:\FreeVideo\runtime\ComfyUI\output")
W, H, FPS = 1080, 1920, 24

MODEL = ROOT / "assets" / "tts" / "kokoro" / "kokoro-v1.0.int8.onnx"
VOICES = ROOT / "assets" / "tts" / "kokoro" / "voices-v1.0.bin"
VOICE_NAME = "af_heart"
LANG = "en-us"
SPEED = 0.96
FRAME_TIMES = [0.2, 0.7, 1.2, 1.7, 2.2, 2.7, 3.2]
# Smallest one-pass profile: 320x576, 4 s, 4 steps.
AI_SEED = 20261201
AI_PROMPT = (
    "vertical 9:16 cinematic underwater scene, clear deep blue water, soft shafts "
    "of light from the surface, gentle drifting particles and very faint concentric "
    "ripple rings in the water, calm still camera, no fish, no people, no text, "
    "no letters, no watermark, no logos, no buildings"
)
# Checked, already AI-generated underwater clip; used only if generation fails.
FALLBACK_CLIP = ROOT / "assets" / "ocean2500" / "deep" / "clip1.mp4"

SCENES = [
    {"narr": "Sound is faster in water, not slower; a University of California page says about four times that of air.",
     "big": "Water: ~4x faster", "sub": "About 4x — UCLA Physics 5B",
     "src": "Source: University of California, Los Angeles",
     "kind": "hook", "captions": ["Water: ~4x faster", "Air: slower"]},
    {"narr": "Its table lists one thousand four hundred eighty meters per second in water, three hundred forty three in air.",
     "big": "1480 vs 343", "sub": "Meters per second, at 20°C — UCLA",
     "src": "Source: UCLA Physics 5B",
     "kind": "table", "captions": ["Water: 1480 m/s", "Air: 343 m/s"]},
    {"narr": "NOAA says sound moves much faster in water, and its sound channel carries waves thousands of miles.",
     "big": "NOAA", "sub": "Faster in water; channel carries sound",
     "src": "Source: NOAA Ocean Service",
     "kind": "noaa", "captions": ["NOAA: faster in water", "Channel: thousands of miles"]},
    {"narr": "Boston University says liquids have higher bulk modulus, so they resist compression and carry sound faster.",
     "big": "Bulk modulus", "sub": "Liquids resist compression",
     "src": "Source: Boston University Physics",
     "kind": "bu", "captions": ["Liquids: higher bulk modulus", "Harder to compress"]},
    {"narr": "So underwater, the air is not the fast lane.",
     "big": "Water is faster", "sub": "Water wins",
     "src": "Source: UCLA / NOAA / Boston U.",
     "kind": "lane", "captions": ["Water is faster", "Air: slower"]},
    {"narr": "We can say water is faster. One fixed speed is not in sources. We did not check the original paper.",
     "big": "What we can say", "sub": "Original paper: not checked",
     "src": "Sources: UCLA / NOAA / Boston U.",
     "kind": "split", "captions": ["Water is faster", "One fixed speed: not in sources"]},
]
FINAL_CARD = dict(SCENES[-1], big="Water is faster",
                  sub="Original paper: not checked",
                  src="Sources: UCLA / NOAA / Boston U.")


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


def draw_hook(d):
    """Two speed arrows: the water arrow is roughly four times the air arrow."""
    arrow(d, (150, 700), (330, 700), (255, 220, 150, 235), 14, 26)
    arrow(d, (150, 880), (870, 880), (140, 220, 255, 245), 14, 26)
    fit_text(d, "air", 150, 620, 38, "Medium", (255, 235, 190, 245), 180)
    fit_text(d, "water", 150, 800, 38, "Medium", (205, 240, 255, 245), 220)
    d.rounded_rectangle([650, 600, 980, 740], radius=24, fill=(3, 30, 62, 225))
    fit_text(d, "about 4x", 680, 630, 48, "Bold", (255, 255, 255, 255), 270, center=True)


def draw_table(d):
    d.rounded_rectangle([90, 800, 500, 1140], radius=28, fill=(8, 52, 92, 230))
    d.rounded_rectangle([580, 800, 990, 1140], radius=28, fill=(58, 40, 64, 230))
    fit_text(d, "water", 110, 830, 42, "Bold", (205, 240, 255, 255), 370, center=True)
    fit_text(d, "1480 m/s", 110, 930, 56, "Bold", (255, 255, 255, 255), 370, center=True)
    fit_text(d, "air", 600, 830, 42, "Bold", (255, 225, 190, 255), 370, center=True)
    fit_text(d, "343 m/s", 600, 930, 56, "Bold", (255, 255, 255, 255), 370, center=True)
    arrow(d, (520, 1030), (565, 1030), (255, 215, 145, 235), 10, 20)


def draw_noaa(d):
    d.rounded_rectangle([100, 790, 980, 1190], radius=28, fill=(6, 44, 82, 220))
    arrow(d, (230, 870), (230, 1030), (150, 220, 255, 235), 12, 24)
    arrow(d, (850, 1130), (850, 970), (150, 220, 255, 235), 12, 24)
    d.line([(230, 1030), (430, 1100), (650, 1000), (850, 970)],
           fill=(255, 215, 140, 235), width=10)
    fit_text(d, "sound channel", 330, 820, 44, "Bold", (255, 255, 255, 255), 420, center=True)
    fit_text(d, "thousands of miles", 310, 1130, 36, "Medium", (215, 240, 255, 245), 470, center=True)


def draw_bu(d):
    d.rounded_rectangle([100, 810, 470, 1160], radius=28, fill=(62, 38, 62, 225))
    d.rounded_rectangle([620, 810, 990, 1160], radius=28, fill=(8, 54, 92, 225))
    fit_text(d, "gas", 120, 850, 44, "Bold", (255, 225, 195, 255), 330, center=True)
    fit_text(d, "liquid", 640, 850, 44, "Bold", (205, 240, 255, 255), 330, center=True)
    for i in range(3):
        d.line([(190 + i * 70, 1010), (220 + i * 70, 920)],
               fill=(255, 225, 195, 220), width=8)
    for i in range(3):
        d.line([(710 + i * 70, 1010), (740 + i * 70, 900)],
               fill=(150, 220, 255, 235), width=8)
    arrow(d, (490, 990), (595, 990), (255, 215, 140, 235), 12, 24)
    fit_text(d, "bulk modulus up", 250, 1080, 34, "Medium", (220, 240, 255, 245), 620, center=True)


def draw_lane(d):
    d.rounded_rectangle([120, 800, 960, 1130], radius=28, fill=(5, 36, 72, 225))
    fit_text(d, "air", 180, 850, 42, "Medium", (255, 225, 190, 245), 230, center=True)
    fit_text(d, "water", 640, 850, 42, "Medium", (205, 240, 255, 245), 230, center=True)
    arrow(d, (300, 990), (410, 990), (255, 225, 190, 220), 10, 20)
    arrow(d, (670, 990), (890, 990), (140, 220, 255, 245), 12, 24)
    fit_text(d, "fast lane", 370, 1060, 34, "Regular", (255, 255, 255, 245), 340, center=True)


def draw_split(d):
    d.rounded_rectangle([90, 790, 500, 1210], radius=28, fill=(10, 60, 90, 230))
    d.rounded_rectangle([580, 790, 990, 1210], radius=28, fill=(56, 30, 55, 230))
    fit_text(d, "We can say", 120, 850, 46, "Bold", (220, 245, 255, 255), 350)
    fit_text(d, "water is", 120, 950, 38, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "faster", 120, 1030, 38, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "Not in sources", 610, 850, 44, "Bold", (255, 225, 210, 255), 350)
    fit_text(d, "one fixed speed", 610, 950, 34, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "for all depths", 610, 1030, 34, "Medium", (255, 255, 255, 245), 350)
    fit_text(d, "Original paper: not checked", 130, 1250, 32, "Regular",
             (255, 235, 210, 245), 830, center=True)


def draw_finalcard(d):
    arrow(d, (180, 790), (360, 790), (255, 220, 150, 235), 14, 26)
    arrow(d, (180, 970), (900, 970), (140, 220, 255, 245), 14, 26)
    fit_text(d, "air", 180, 710, 38, "Medium", (255, 235, 190, 245), 180)
    fit_text(d, "water", 180, 890, 38, "Medium", (205, 240, 255, 245), 220)


DRAW = {"hook": draw_hook, "table": draw_table, "noaa": draw_noaa,
        "bu": draw_bu, "lane": draw_lane, "split": draw_split,
        "finalcard": draw_finalcard}


def draw_scene_image(scene, path):
    idx = {"hook": 1, "table": 2, "noaa": 3, "bu": 4,
           "lane": 5, "split": 6, "finalcard": 7}
    kind = scene["kind"]
    img = ai_background(idx[kind])
    d = ImageDraw.Draw(img, "RGBA")
    DRAW[kind](d)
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


def make_audio(force=False):
    wavs = []
    for i, scene in enumerate(SCENES, 1):
        wav = OUT / f"sound_in_water_scene{i}.wav"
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
    audio = OUT / "sound_in_water_narration.wav"
    with wave.open(str(audio), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(frames))
    with wave.open(str(audio), "rb") as wf:
        duration = wf.getnframes() / wf.getframerate()
    (OUT / "sound_in_water_scene_starts.json").write_text(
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
    (OUT / "sound_in_water.srt").write_text("\n".join(lines), encoding="utf8")


def extract_frames(dest):
    AI_BG.mkdir(parents=True, exist_ok=True)
    for idx, t in enumerate(FRAME_TIMES, 1):
        target = AI_BG / f"bg{idx}.png"
        cmd = [FFMPEG, "-y", "-ss", f"{t:.2f}", "-i", str(dest),
               "-frames:v", "1", "-vf", f"scale={W}:{H}", str(target)]
        subprocess.run(cmd, check=True, capture_output=True)
    print("AI_CLIP", dest)
    print("AI_FRAMES", [str(AI_BG / f"bg{i}.png") for i in range(1, 8)])


def reuse_checked_clip(reason):
    """Only a checked AI-generated underwater clip may substitute on failure."""
    if not FALLBACK_CLIP.exists():
        raise RuntimeError(f"generation failed ({reason}) and fallback clip is missing")
    dest = AI_BG / "sound_in_water_reused_clip.mp4"
    shutil.copyfile(FALLBACK_CLIP, dest)
    extract_frames(dest)
    print("DEVIATION", "AI generation failed; reused checked AI underwater clip", reason)
    print("BACKGROUND_REUSED", dest)


def generate_background():
    """Queue one low-memory FreeVideo job; reuse a checked AI clip on failure."""
    sys.path.insert(0, r"E:\yt-shorts-kit")
    from ytkit import freevideo
    AI_BG.mkdir(parents=True, exist_ok=True)
    running, pending = freevideo.queue_state()
    print("QUEUE_BEFORE", running, pending)
    if running or pending:
        reuse_checked_clip(f"queue busy: {running} running, {pending} pending")
        return
    try:
        graph = freevideo.graph(AI_PROMPT, 320, 576, 4.0, seed=AI_SEED,
                                quality="fastest", base_steps=4)
        response = freevideo.post("/prompt", {"prompt": graph}, timeout=90)
        pid = response.get("prompt_id")
        if not pid:
            raise RuntimeError(f"no prompt id: {response}")
        print("PROMPT_ID", pid)
        entry, status = freevideo.wait(pid, limit=1800, poll=15)
        if entry is None:
            raise RuntimeError(f"generation failed: {status}")
        clip = freevideo.video_of(entry, output_root=FV_OUTPUT)
        if clip is None or not Path(clip).exists():
            raise RuntimeError(f"no mp4 produced: status={status}, outputs={entry.get('outputs')}")
        dest = AI_BG / "sound_in_water_clip.mp4"
        shutil.copyfile(clip, dest)
        extract_frames(dest)
        print("BACKGROUND_NEW", dest)
        print("STATUS", status)
    except Exception as exc:
        reuse_checked_clip(str(exc))


def build(force=False):
    audio, starts, duration = make_audio(force=force)
    make_srt(starts, duration)
    ends = list(starts[1:]) + [duration]
    scene_lengths = [ends[i] - starts[i] for i in range(len(SCENES))]
    for i, length in enumerate(scene_lengths, 1):
        if not 3 <= length <= 9:
            raise RuntimeError(f"scene {i} length {length:.3f}s outside 3-9s")
    final_at = ends[-1] - 3.0
    if not starts[-1] < final_at < duration:
        raise RuntimeError("final card does not fit inside the closing scene")
    final_card = OUT / "sound_in_water_overlay7.png"
    draw_scene_image(dict(FINAL_CARD, kind="finalcard"), final_card)
    lines = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"sound_in_water_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        if i + 1 < len(SCENES):
            lines += [f"file '{img}'", f"duration {ends[i] - starts[i]:.3f}"]
        else:
            lines += [f"file '{img}'", f"duration {final_at - starts[i]:.3f}",
                      f"file '{final_card}'", f"duration {ends[i] - final_at:.3f}"]
    lines.append(f"file '{final_card}'")
    (OUT / "sound_in_water_list.txt").write_text("\n".join(lines), encoding="utf8")

    bgm = ROOT / "assets" / "bgm_maou" / "maou_bgm_piano12.mp3"
    final = OUT / "sound_in_water_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "sound_in_water_list.txt"),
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
    else:
        build(force="--force-audio" in sys.argv)
