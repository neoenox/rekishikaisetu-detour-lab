"""Build the Short: why the night sky is dark (Olbers' paradox).

Title: "The Night Sky Is Dark for a Reason #Shorts" (no question mark).
Slot: 2027-01-15 21:30 JST. Narration: local Kokoro-82M `af_heart`.
Background: seven tightly cropped frames from an already-checked AI-generated
FreeVideo / MiniMax H3 star-field clip copied into `assets/ai_dark_sky/`.
A new low-memory FreeVideo job was tried first (2026-11-30, prompt id
`e5bfb104-829e-4eef-8e3e-4e4926a45e60`) but failed at encoder_compute with
"MemoryError: RAM guard: system_or_commit_pressure"; outputs={}, no mp4.
Per SPEC.md §4 no vector art, photo, stock image or real footage was used as a
substitute: the checked star-field clip from `assets/ai_star_twinkle/` was
reused, with a tighter centre crop recorded in VIDEO_DARK_SKY.md.

Sources opened directly with `read` on 2026-11-30:
  NASA Science, "Overview" / "Universe glossary" (13.8 billion years)
      https://science.nasa.gov/universe/overview/?full=1
      https://science.nasa.gov/universe/glossary/
  ESA Science & Technology, "Cosmology" (Olbers' paradox and its solutions)
      https://sci.esa.int/web/education/-/35775-cosmology
  Penn State, ASTRO 801, "Olbers' Paradox" (surface brightness of every shell)
      https://courses.ems.psu.edu/astro801/content/l10_p2.html
  University of Oregon, "Olbers's Paradox" (read for corroboration only)
      https://pages.uoregon.edu/imamura/123cs/lecture-5/olbers.html
All are first-party agency or university pages, not the original research paper.
We did not check the original paper. The opening number is quoted from NASA.

Usage:
  python build_dark_sky.py --generate-bg   # one low-memory attempt; failed already
  python build_dark_sky.py --reuse-bg      # checked clip -> tighter cropped frames
  python build_dark_sky.py --measure       # narration timing only
  python build_dark_sky.py                 # final assembly, once
"""
import argparse
import json
import shutil
import sys
import subprocess
import wave
from array import array
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from detour_ffmpeg import ffmpeg as _ffmpeg
FFMPEG = _ffmpeg()

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_dark_sky"
CHECKED_CLIP = ROOT / "assets" / "ai_star_twinkle" / "star_twinkle_clip.mp4"
W, H, FPS = 1080, 1920, 24

MODEL = ROOT / "assets" / "tts" / "kokoro" / "kokoro-v1.0.int8.onnx"
VOICES = ROOT / "assets" / "tts" / "kokoro" / "voices-v1.0.bin"
VOICE_NAME = "af_heart"
LANG = "en-us"
SPEED = 0.88

KIT = Path(r"E:\yt-shorts-kit")
FV_OUTPUT = Path(r"E:\FreeVideo\runtime\ComfyUI\output")
AI_PROMPT = (
    "Vertical 9:16 cinematic dark night sky above a silent mountain ridge, "
    "thousands of tiny stars and a faint band of the Milky Way, deep indigo "
    "black sky, no Moon, no city lights, no people, no text, no logos, no "
    "diagrams, slow gentle star drift"
)
AI_SEED = 2026113015
# Crop 60% of each dimension of the 320x576 source clip (1.67x tighter).
AI_CROP = (192, 344, 64, 56)
FRAME_TIMES = [0.2, 0.7, 1.2, 1.7, 2.2, 2.7, 3.2]

SCENES = [
    {"narr": "13.8 billion years, and the night sky is still dark. NASA gives that age. Time is the clue.",
     "big": "13.8 billion years", "sub": "NASA — still dark",
     "src": "Source: NASA Science", "kind": "open",
     "captions": ["13.8 billion years", "NASA — still dark"]},
    {"narr": "The European Space Agency: every direction in an eternal universe should end on a star.",
     "big": "Every direction", "sub": "a star — ESA",
     "src": "Source: European Space Agency", "kind": "directions",
     "captions": ["Every direction", "a star — ESA"]},
    {"narr": "Penn State: more distant stars are fainter, but far more numerous. The sky should look like daytime.",
     "big": "Fainter, more stars", "sub": "daytime sky — Penn State",
     "src": "Source: Penn State ASTRO 801", "kind": "shells",
     "captions": ["Fainter, more stars", "daytime sky — Penn State"]},
    {"narr": "The European Space Agency says light from the farthest corners has not reached us.",
     "big": "Light still traveling", "sub": "not here yet — ESA",
     "src": "Source: European Space Agency", "kind": "travel",
     "captions": ["Light still traveling", "not here yet — ESA"]},
    {"narr": "We can say: light takes time. Not in checked sources: the original paper's result.",
     "big": "We can say", "sub": "What is not in sources",
     "src": "Evidence limit", "kind": "split",
     "captions": ["Light takes time", "Not in sources"]},
    {"narr": "13.8 billion years, and still dark. We did not check the original paper.",
     "big": "13.8 billion years", "sub": "still dark",
     "src": "Original paper: not checked", "kind": "close",
     "captions": ["13.8 billion years", "still dark"]},
]
FINAL_CARD = {
    "big": "13.8 billion years", "sub": "still dark",
    "src": "Original paper: not checked", "kind": "final",
    "captions": ["13.8 billion years", "still dark"],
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
            "Use --reuse-bg with an already-checked AI clip, never vector art."
        )
    clip = freevideo.video_of(entry, output_root=FV_OUTPUT)
    if clip is None or not Path(clip).exists():
        raise RuntimeError(
            f"FreeVideo produced no mp4: {entry.get('outputs')}; "
            "use --reuse-bg with an already-checked AI clip."
        )
    dest = AI_BG / "fv_clip.mp4"
    shutil.copyfile(clip, dest)
    extract_frames(dest)
    print("AI_CLIP", dest)


def reuse_checked_clip():
    """Deviation permitted by SPEC §4 after the RAM-guard failure."""
    if not CHECKED_CLIP.exists():
        raise FileNotFoundError(f"checked AI clip missing: {CHECKED_CLIP}")
    AI_BG.mkdir(parents=True, exist_ok=True)
    dest = AI_BG / "dark_sky_source_clip.mp4"
    shutil.copyfile(CHECKED_CLIP, dest)
    extract_frames(dest)
    print("REUSED_CHECKED_AI_CLIP", dest)


def extract_frames(clip):
    AI_BG.mkdir(parents=True, exist_ok=True)
    cw, ch, cx, cy = AI_CROP
    vf = f"crop={cw}:{ch}:{cx}:{cy},scale={W}:{H}"
    for idx, t in enumerate(FRAME_TIMES, 1):
        target = AI_BG / f"bg{idx}.png"
        cmd = [FFMPEG, "-y", "-ss", f"{t:.2f}", "-i", str(clip),
               "-frames:v", "1", "-vf", vf, str(target)]
        subprocess.run(cmd, check=True, capture_output=True)
    print("AI_FRAMES", len(FRAME_TIMES), AI_BG, "CROP", AI_CROP)


def ai_background(idx):
    path = AI_BG / f"bg{idx}.png"
    if not path.exists():
        raise FileNotFoundError(
            f"missing AI background frame: {path}. Run --reuse-bg first; "
            "no vector or photo substitute is allowed."
        )
    img = Image.open(path).convert("RGBA").resize((W, H), Image.LANCZOS)
    shade = Image.new("RGBA", (W, H), (4, 14, 32, 66))
    return Image.alpha_composite(img, shade)


def arrow(d, p1, p2, color, width=9, head=22):
    d.line([p1, p2], fill=color, width=width)
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    length = max(1.0, (dx * dx + dy * dy) ** 0.5)
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    for s in (-1, 1):
        q = (p2[0] - ux * head + s * px * head * 0.55,
             p2[1] - uy * head + s * py * head * 0.55)
        d.line([p2, q], fill=color, width=width)


def draw_open(d):
    d.ellipse([520, 930, 560, 970], fill=(255, 245, 200, 250))
    arrow(d, (540, 920), (540, 1180), (255, 230, 160, 230), 9, 22)
    fit_text(d, "one age", 610, 990, 34, "Regular", (255, 235, 195, 245), 290)
    fit_text(d, "dark sky", 610, 1190, 34, "Regular", (215, 240, 255, 245), 290)


def draw_directions(d):
    for x, name in [(260, "star?"), (540, "star?"), (820, "star?")]:
        d.ellipse([x - 16, 870, x + 16, 902], fill=(255, 240, 200, 245))
        arrow(d, (540, 1300), (x, 920), (255, 232, 175, 215), 8, 20)
        fit_text(d, name, x - 55, 790, 32, "Regular", (255, 240, 205, 245), 130)
    fit_text(d, "every sight line", 380, 1320, 32, "Medium", (215, 240, 255, 245), 320)


def draw_shells(d):
    for x in (350, 720):
        d.ellipse([x - 14, 950, x + 14, 978], fill=(255, 240, 200, 245))
    arrow(d, (350, 990), (350, 1240), (255, 230, 165, 225), 9, 22)
    arrow(d, (720, 990), (720, 1240), (150, 215, 255, 220), 9, 22)
    fit_text(d, "fainter", 200, 1270, 34, "Medium", (255, 235, 190, 245), 250)
    fit_text(d, "more stars", 590, 1270, 34, "Medium", (185, 225, 255, 245), 300)


def draw_travel(d):
    d.ellipse([520, 880, 560, 920], fill=(255, 245, 200, 250))
    for y in range(950, 1230, 55):
        d.line([(540, y), (540, y + 28)], fill=(255, 235, 185, 225), width=8)
    arrow(d, (540, 1230), (540, 1300), (255, 230, 160, 225), 9, 22)
    fit_text(d, "far star", 610, 900, 34, "Regular", (255, 235, 195, 245), 260)
    fit_text(d, "still traveling", 610, 1180, 34, "Regular", (215, 240, 255, 245), 300)


def draw_split(d):
    d.rounded_rectangle([100, 800, 500, 1240], radius=28, fill=(10, 60, 90, 215))
    d.rounded_rectangle([580, 800, 980, 1240], radius=28, fill=(55, 30, 55, 215))
    fit_text(d, "We can say", 130, 860, 42, "Bold", (220, 245, 255, 255), 330)
    fit_text(d, "Light takes", 130, 960, 36, "Medium", (255, 255, 255, 245), 330)
    fit_text(d, "time", 130, 1040, 36, "Medium", (255, 255, 255, 240), 330)
    fit_text(d, "Not in sources", 610, 860, 42, "Bold", (255, 225, 210, 255), 340)
    fit_text(d, "Paper result", 610, 960, 36, "Medium", (255, 255, 255, 245), 320)
    fit_text(d, "not checked", 610, 1040, 34, "Medium", (255, 255, 255, 240), 320)


def draw_close(d):
    arrow(d, (540, 1300), (540, 900), (255, 230, 160, 225), 9, 22)
    fit_text(d, "Sources: NASA / European Space Agency / Penn State", 100, 1290, 27,
             "Regular", (220, 235, 255, 245), 880, center=True)


def draw_final(d):
    draw_close(d)


DRAW = {"open": draw_open, "directions": draw_directions, "shells": draw_shells,
        "travel": draw_travel, "split": draw_split, "close": draw_close,
        "final": draw_final}


def draw_scene_image(scene, path):
    idx = {"open": 1, "directions": 2, "shells": 3, "travel": 4,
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
        wav = OUT / f"dark_sky_scene{i}.wav"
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

    audio = OUT / "dark_sky_narration.wav"
    with wave.open(str(audio), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(piece.tobytes() for piece in frames))
    with wave.open(str(audio), "rb") as wf:
        real_duration = wf.getnframes() / wf.getframerate()
    (OUT / "dark_sky_scene_starts.json").write_text(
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
    (OUT / "dark_sky.srt").write_text("\n".join(lines), encoding="utf8")


def build():
    audio, starts, duration = make_audio()
    if not 30.0 <= duration <= 45.0:
        raise RuntimeError(f"audio duration {duration:.3f}s is outside 30-45s")
    spans = [starts[i + 1] - starts[i] for i in range(len(starts) - 1)] + [duration - starts[-1]]
    if any(not 3.0 <= span <= 9.5 for span in spans):
        raise RuntimeError(f"scene length outside 3-9 s: {spans}")
    make_srt(starts, duration)
    ends = list(starts[1:]) + [duration]
    final_at = starts[5] + 2.0
    assert starts[5] < final_at < duration
    final_card = OUT / "dark_sky_overlay7.png"
    draw_scene_image(FINAL_CARD, final_card)
    lines = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"dark_sky_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        if i + 1 < len(SCENES):
            lines += [f"file '{img}'", f"duration {ends[i] - starts[i]:.3f}"]
        else:
            lines += [f"file '{img}'", f"duration {final_at - starts[i]:.3f}",
                      f"file '{final_card}'", f"duration {ends[i] - final_at:.3f}"]
    lines.append(f"file '{final_card}'")
    (OUT / "dark_sky_list.txt").write_text("\n".join(lines), encoding="utf8")

    bgm = ROOT / "assets" / "bgm_maou" / "maou_bgm_piano12.mp3"
    final = OUT / "dark_sky_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0",
        "-i", str(OUT / "dark_sky_list.txt"),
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
    print("SCENE_SPANS", spans)
    print("DURATION", duration)
    print("FINAL_CARD_AT", final_at)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--generate-bg", action="store_true")
    ap.add_argument("--reuse-bg", action="store_true")
    ap.add_argument("--measure", action="store_true")
    args = ap.parse_args()
    if args.generate_bg:
        generate_ai_background()
    elif args.reuse_bg:
        reuse_checked_clip()
    elif args.measure:
        audio, starts, duration = make_audio()
        spans = [starts[i + 1] - starts[i] for i in range(len(starts) - 1)] + [duration - starts[-1]]
        print("DURATION", duration)
        print("SCENE_STARTS", starts)
        print("SCENE_SPANS", spans)
    else:
        build()
