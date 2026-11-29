"""Build the Short: fog is a cloud at ground level.

Title: "Fog Is a Cloud You Can Walk Through #Shorts" (no question mark). Slot:
2026-01-01 21:30 JST. Narration: local Kokoro-82M `af_heart`. Background:
frames from one purpose-made AI fog clip generated with FreeVideo (MiniMax
H3) at low-memory settings; heading/source cards, arrows, label panels and
two-line keyword captions are overlays on those AI frames. Music:
魔王魂 "Piano 12", not synthetic, mixed low.

Sources opened directly with `read` on 2026-11-29:
  NOAA NESDIS, "What's the Difference Between Fog and Clouds?" (2 Sep 2025)
      https://www.nesdis.noaa.gov/about/k-12-education/atmosphere/whats-the-difference-between-fog-and-clouds
  NOAA / National Weather Service, JetStream "Types of Weather Phenomena"
      https://www.noaa.gov/jetstream/synoptic/types-of-weather-phenomena
  NOAA / National Weather Service, JetStream "Weather Glossary: F's"
      https://www.noaa.gov/jetstream/appendix/weather-glossary-f
  NASA Earthdata, "Fog"
      https://www.earthdata.nasa.gov/topics/atmosphere/fog
All are official first-party agency pages, not the original research paper.
We did not check the original paper. The one-kilometre hook number is quoted
from the checked NOAA/NWS pages, not invented or calculated.

Usage:
  python build_fog_cloud.py --generate-bg   # one FreeVideo clip + frames
  python build_fog_cloud.py --measure       # narration timing only
  python build_fog_cloud.py                 # build final video once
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
AI_BG = ROOT / "assets" / "ai_fog_cloud"
W, H, FPS = 1080, 1920, 24

MODEL = ROOT / "assets" / "tts" / "kokoro" / "kokoro-v1.0.int8.onnx"
VOICES = ROOT / "assets" / "tts" / "kokoro" / "voices-v1.0.bin"
VOICE_NAME = "af_heart"
LANG = "en-us"
SPEED = 0.88

KIT = Path(r"E:\yt-shorts-kit")
FV_OUTPUT = Path(r"E:\FreeVideo\runtime\ComfyUI\output")
AI_PROMPT = (
    "Vertical 9:16 cinematic view along a quiet forest path on a cool morning, "
    "thick soft white fog hugging the ground between tall trees, low cloud "
    "layer sitting at ground level, visibility fading into pale grey in the "
    "distance, damp grass, soft diffused daylight, calm still air, "
    "no people, no animals, no text, no logos, no rain, no smoke"
)
AI_SEED = 20261229
FRAME_TIMES = [0.3, 1.1, 1.9, 2.7, 3.5, 4.3, 5.1]

SCENES = [
    {"narr": "Fog is a cloud you can walk through. NOAA's fog line: under one kilometre of visibility.",
     "big": "Ground-level cloud", "sub": "Under 1 km — NOAA/NWS",
     "src": "Source: NOAA/NWS JetStream", "kind": "walk",
     "captions": ["Ground-level cloud", "Under 1 km — NOAA/NWS"]},
    {"narr": "NOAA's satellite service says fog is a kind of cloud that touches the ground.",
     "big": "Cloud touches ground", "sub": "NOAA NESDIS",
     "src": "Source: NOAA NESDIS", "kind": "touch",
     "captions": ["Cloud touches ground", "NOAA NESDIS"]},
    {"narr": "NASA Earthdata describes fog as ground-level clouds of tiny water droplets.",
     "big": "Ground-level clouds", "sub": "Tiny droplets — NASA",
     "src": "Source: NASA Earthdata", "kind": "droplets",
     "captions": ["Ground-level clouds", "Tiny droplets — NASA"]},
    {"narr": "NOAA's National Weather Service says fog stays suspended; unlike drizzle, it does not fall.",
     "big": "Does not fall", "sub": "Unlike drizzle — NWS",
     "src": "Source: NOAA/NWS JetStream", "kind": "suspended",
     "captions": ["Does not fall", "Unlike drizzle — NWS"]},
    {"narr": "What we can say: a ground-level cloud under one kilometre, made of droplets.",
     "big": "We can say", "sub": "Ground-level cloud",
     "src": "Sources: NOAA / NASA", "kind": "say",
     "captions": ["We can say", "Ground-level cloud"]},
    {"narr": "What we cannot say: the original paper's definition. We did not check it. A cloud you can walk through.",
     "big": "We cannot say", "sub": "Original paper: not checked",
     "src": "Evidence limit", "kind": "cannot",
     "captions": ["Not in sources", "Original paper"]},
]
FINAL_CARD = {
    "big": "Fog is a cloud", "sub": "You can walk through",
    "src": "Original paper: not checked", "kind": "final",
    "captions": ["A cloud you can", "walk through"],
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
           stroke_fill=(2, 18, 45, 255))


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
        raise RuntimeError(f"FreeVideo generation failed: {status}. "
                           "No substitute background will be used.")
    clip = freevideo.video_of(entry, output_root=FV_OUTPUT)
    if clip is None or not Path(clip).exists():
        raise RuntimeError(f"FreeVideo produced no mp4: {entry.get('outputs')}")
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
    shade = Image.new("RGBA", (W, H), (6, 12, 28, 62))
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


def draw_walk(d):
    # The fog itself is in the AI frame. No hand-drawn fog: only a label.
    fit_text(d, "inside the cloud", 120, 1270, 36, "Regular",
             (225, 240, 255, 245), 420, center=True)


def draw_touch(d):
    arrow(d, (540, 900), (540, 1300), (230, 245, 255, 235), 12, 28)
    fit_text(d, "cloud base", 610, 900, 34, "Regular", (225, 240, 255, 245), 300)
    fit_text(d, "ground", 610, 1220, 34, "Regular", (255, 225, 200, 245), 260)


def draw_droplets(d):
    for x, y in ((360, 1000), (530, 1100), (720, 980)):
        d.ellipse([x - 9, y - 9, x + 9, y + 9], outline=(200, 235, 255, 230), width=5)
    arrow(d, (780, 1180), (600, 1070), (200, 235, 255, 235), 9, 22)
    fit_text(d, "tiny droplets", 150, 1240, 34, "Regular", (215, 240, 255, 245), 360)


def draw_suspended(d):
    arrow(d, (540, 1330), (540, 940), (255, 225, 150, 240), 12, 26)
    d.line([(320, 1350), (760, 1350)], fill=(255, 225, 200, 180), width=8)
    fit_text(d, "stays up", 620, 1010, 34, "Regular", (255, 235, 200, 245), 300)
    fit_text(d, "not falling", 110, 1370, 32, "Regular", (220, 235, 255, 245), 320)


def draw_say(d):
    d.rounded_rectangle([100, 820, 980, 1230], radius=28, fill=(10, 60, 90, 220))
    fit_text(d, "We can say", 140, 880, 46, "Bold", (220, 245, 255, 255), 340)
    fit_text(d, "Ground-level cloud", 140, 980, 38, "Medium", (255, 255, 255, 245), 560)
    fit_text(d, "Under 1 km, droplets", 140, 1080, 32, "Regular", (255, 255, 255, 235), 520)


def draw_cannot(d):
    d.rounded_rectangle([100, 800, 980, 1290], radius=28, fill=(55, 30, 55, 225))
    fit_text(d, "We cannot say", 140, 850, 46, "Bold", (255, 225, 210, 255), 360)
    fit_text(d, "Original paper", 140, 950, 40, "Medium", (255, 255, 255, 245), 460)
    fit_text(d, "Not checked", 140, 1040, 36, "Medium", (255, 255, 255, 240), 360)
    fit_text(d, "Not in checked sources", 140, 1130, 30, "Regular", (255, 255, 255, 235), 520)


def draw_final(d):
    arrow(d, (540, 1300), (540, 830), (230, 245, 255, 225), 10, 24)
    fit_text(d, "Sources: NOAA NESDIS / NOAA NWS / NASA", 140, 1240, 29,
             "Regular", (220, 235, 255, 245), 800, center=True)


DRAW = {"walk": draw_walk, "touch": draw_touch, "droplets": draw_droplets,
        "suspended": draw_suspended, "say": draw_say, "cannot": draw_cannot,
        "final": draw_final}


def draw_scene_image(scene, path):
    idx = {"walk": 1, "touch": 2, "droplets": 3, "suspended": 4,
           "say": 5, "cannot": 6, "final": 7}[scene["kind"]]
    img = ai_background(idx)
    d = ImageDraw.Draw(img, "RGBA")
    DRAW[scene["kind"]](d)
    d.rounded_rectangle([70, 470, W - 70, 750], radius=36, fill=(2, 18, 45, 210))
    fit_text(d, scene["big"], 110, 510, 76, "Bold", (255, 255, 255, 255), 880, stroke=3)
    fit_text(d, scene["sub"], 110, 620, 42, "Regular", (215, 235, 255, 255), 880, stroke=3)
    fit_text(d, scene["src"], 110, 690, 32, "Regular", (170, 210, 245, 255), 880, stroke=3)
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
    """Re-synth only the corrected scene; keep the previous scene starts."""
    timings = OUT / "fog_cloud_scene_starts.json"
    old = json.loads(timings.read_text(encoding="utf8")) if timings.exists() else None
    for i, scene in enumerate(SCENES, 1):
        wav = OUT / f"fog_cloud_scene{i}.wav"
        if i == 2:  # only scene 2 wording changed after review
            synth_scene(scene["narr"], wav)
        if i in (1, 2):  # scene 1 had the reported silent opening
            trim_leading_silence(wav)

    wavs = [OUT / f"fog_cloud_scene{i}.wav" for i in range(1, len(SCENES) + 1)]
    pieces, rate = [], None
    for p in wavs:
        with wave.open(str(p), "rb") as w:
            rate = w.getframerate()
            pieces.append(array("h", w.readframes(w.getnframes())))

    if old is None:
        starts = []
        acc = 0.0
        for piece in pieces:
            starts.append(acc)
            acc += len(piece) / rate + 0.2
        total = acc + 0.8
    else:
        starts = [float(t) for t in old["scene_starts"]]
        total = float(old["audio_duration"])

    frames = []
    for i, piece in enumerate(pieces):
        if i < len(pieces) - 1:
            span = starts[i + 1] - starts[i] - 0.2
        else:
            span = total - starts[i] - 1.0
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

    audio = OUT / "fog_cloud_narration.wav"
    with wave.open(str(audio), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(piece.tobytes() for piece in frames))
    with wave.open(str(audio), "rb") as wf:
        duration = wf.getnframes() / wf.getframerate()
    timings.write_text(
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
    (OUT / "fog_cloud.srt").write_text("\n".join(lines), encoding="utf8")


def build():
    audio, starts, duration = make_audio()
    if not 30.0 <= duration <= 45.0:
        raise RuntimeError(f"audio duration {duration:.3f}s is outside 30-45s")
    make_srt(starts, duration)
    ends = list(starts[1:]) + [duration]
    final_at = starts[5] + 2.0
    assert starts[5] < final_at < duration
    final_card = OUT / "fog_cloud_overlay7.png"
    draw_scene_image(FINAL_CARD, final_card)
    lines = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"fog_cloud_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        if i + 1 < len(SCENES):
            lines += [f"file '{img}'", f"duration {ends[i] - starts[i]:.3f}"]
        else:
            lines += [f"file '{img}'", f"duration {final_at - starts[i]:.3f}",
                      f"file '{final_card}'", f"duration {ends[i] - final_at:.3f}"]
    lines.append(f"file '{final_card}'")
    (OUT / "fog_cloud_list.txt").write_text("\n".join(lines), encoding="utf8")

    bgm = ROOT / "assets" / "bgm_maou" / "maou_bgm_piano12.mp3"
    final = OUT / "fog_cloud_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0",
        "-i", str(OUT / "fog_cloud_list.txt"),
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
