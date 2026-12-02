"""Build the Short: a dry hot road can look wet.

Title: "A Dry Road Can Look Wet #Shorts" (no question mark). Slot: 2026-12-25
21:30 JST. Narration: local Kokoro-82M `af_heart`. Background: frames from one
AI clip generated with FreeVideo (MiniMax H3), low-memory settings; text, arrows
and the can-say / cannot-say panels are overlays on those AI frames. Music:
魔王魂 "Piano 12", not synthetic, mixed low.

Sources opened directly with `read` on 2026-11-29:
  Hong Kong Observatory, "Mirage" (25 May 2020)
      https://www.hko.gov.hk/en/blog/Mirage.html
  Optical Society of America / Florida State University, "Natural Mirage"
      https://osa.magnet.fsu.edu/illusions/naturalmirage.html
  Harvard Natural Sciences Lecture Demonstrations, "Hot Road Mirage"
      https://sciencedemonstrations.fas.harvard.edu/presentations/hot-road-mirage
All are educational pages, not the original research paper. No number from
these pages is used in the script: Harvard's numbers describe a laboratory
roadbed and HKO's describe a separate sea case, so a hook number would imply
an unmeasured road temperature.

Usage:
  python build_hot_road_mirage.py --generate-bg   # one FreeVideo clip + frames
  python build_hot_road_mirage.py --measure       # narration timing only
  python build_hot_road_mirage.py                 # build_final video once
"""
import argparse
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
AI_BG = ROOT / "assets" / "ai_hot_road_mirage"
W, H, FPS = 1080, 1920, 24

MODEL = ROOT / "assets" / "tts" / "kokoro" / "kokoro-v1.0.int8.onnx"
VOICES = ROOT / "assets" / "tts" / "kokoro" / "voices-v1.0.bin"
VOICE_NAME = "af_heart"
LANG = "en-us"
SPEED = 0.88

KIT = Path(r"E:\yt-shorts-kit")
FV_OUTPUT = Path(r"E:\FreeVideo\runtime\ComfyUI\output")
AI_PROMPT = (
    "Wide view down a long empty asphalt road on a very hot sunny day, "
    "distant horizon in the upper third, a thin smooth band of pale blue sky "
    "light shimmering just above the far road surface like an inferior mirage, "
    "dry matte asphalt in the foreground with no water, no puddle, no ripples, "
    "no droplets, no reflections close to the camera, no people, no vehicles, "
    "no text, no logos, cinematic vertical composition"
)
AI_SEED = 20261227
FRAME_TIMES = [0.3, 1.1, 1.9, 2.7, 3.5, 4.3, 5.1]

SCENES = [
    {"narr": "A dry road can look covered in water. The road is dry.",
     "big": "Dry road", "sub": "Looks wet", "src": "Source: Hong Kong Observatory",
     "kind": "dry", "captions": ["Dry road", "Looks wet"]},
    {"narr": "Hong Kong Observatory says the water is an inverted image of the sky above the hot ground.",
     "big": "Not water", "sub": "Inverted sky", "src": "Source: Hong Kong Observatory",
     "kind": "inverted", "captions": ["Not water", "Inverted sky — HKO"]},
    {"narr": "Florida State's optics site says hot air near the road bends light from the sky up toward your eyes.",
     "big": "Light bends up", "sub": "Hot air near road", "src": "Source: FSU Optics",
     "kind": "bend", "captions": ["Light bends up", "Hot air — FSU"]},
    {"narr": "Harvard's hot-road demo shows light bent so much by a temperature gradient that it appears reflected.",
     "big": "Appears reflected", "sub": "Harvard demo", "src": "Source: Harvard",
     "kind": "reflect", "captions": ["Appears reflected", "Harvard demo"]},
    {"narr": "What we can say: that shimmer is displaced skylight.",
     "big": "We can say", "sub": "Displaced skylight", "src": "Sources: HKO / FSU / Harvard",
     "kind": "say", "captions": ["We can say", "Displaced skylight"]},
    {"narr": "What we cannot say: the road's exact temperature. Our checked sources give no field value. A dry road can look wet.",
     "big": "We cannot say", "sub": "Road temperature: not checked", "src": "Evidence limit",
     "kind": "cannot", "captions": ["Not in sources", "Road temperature"]},
]
FINAL_CARD = {
    "big": "Dry road, wet look", "sub": "Not water — displaced sky",
    "src": "Original paper: not checked", "kind": "final",
    "captions": ["Dry road, wet look", "Not water — displaced sky"],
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


def draw_dry(d):
    # The opening's wet-looking shimmer is in the AI frame itself. No sun arrow
    # or hand-drawn water lines: those would imply a mechanism not shown here.
    return


def draw_inverted(d):
    points = [(310, 830), (420, 990), (540, 1230), (660, 990), (770, 830)]
    d.line(points, fill=(120, 220, 255, 220), width=10, joint="curve")
    arrow(d, (700, 990), (770, 830), (120, 220, 255, 235), 10, 24)
    fit_text(d, "sky image", 270, 1090, 34, "Regular", (205, 235, 255, 245), 320)
    fit_text(d, "road stays dry", 620, 1320, 32, "Regular", (255, 225, 200, 245), 340)


def draw_bend(d):
    for x in (320, 540, 760):
        arrow(d, (x, 1260), (x + 40, 830), (255, 205, 130, 235), 10, 24)
    fit_text(d, "hot air", 120, 1300, 34, "Regular", (255, 205, 175, 245), 300)
    fit_text(d, "light bends up", 600, 1300, 34, "Regular", (215, 240, 255, 245), 370)


def draw_reflect(d):
    arrow(d, (540, 1300), (540, 830), (255, 225, 150, 240), 14, 28)
    d.line([(380, 1240), (700, 1240)], fill=(220, 240, 255, 170), width=8)
    fit_text(d, "looks reflected", 620, 1000, 34, "Regular", (255, 235, 200, 245), 340)
    fit_text(d, "no water", 140, 1170, 32, "Regular", (210, 230, 250, 245), 260)


def draw_say(d):
    d.rounded_rectangle([100, 820, 980, 1230], radius=28, fill=(10, 60, 90, 220))
    fit_text(d, "We can say", 140, 880, 46, "Bold", (220, 245, 255, 255), 320)
    fit_text(d, "Displaced skylight", 140, 980, 38, "Medium", (255, 255, 255, 245), 400)
    fit_text(d, "Not water", 140, 1080, 34, "Regular", (255, 255, 255, 235), 340)


def draw_cannot(d):
    d.rounded_rectangle([100, 820, 980, 1280], radius=28, fill=(55, 30, 55, 225))
    fit_text(d, "We cannot say", 140, 880, 46, "Bold", (255, 225, 210, 255), 340)
    fit_text(d, "Road temperature", 140, 980, 40, "Medium", (255, 255, 255, 245), 420)
    fit_text(d, "No field value in checked sources", 140, 1080, 30, "Regular", (255, 255, 255, 240), 500)
    fit_text(d, "Dry road, wet look", 140, 1170, 34, "Medium", (255, 225, 200, 245), 420)


def draw_final(d):
    arrow(d, (540, 1300), (540, 830), (255, 225, 150, 225), 10, 24)
    fit_text(d, "Sources: HKO / FSU / Harvard", 180, 1240, 30, "Regular", (220, 235, 255, 245), 720)


DRAW = {"dry": draw_dry, "inverted": draw_inverted, "bend": draw_bend,
        "reflect": draw_reflect, "say": draw_say, "cannot": draw_cannot,
        "final": draw_final}


def draw_scene_image(scene, path):
    idx = {"dry": 1, "inverted": 2, "bend": 3, "reflect": 4,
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


def make_audio():
    wavs = []
    for i, scene in enumerate(SCENES, 1):
        wav = OUT / f"hot_road_mirage_scene{i}.wav"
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
    audio = OUT / "hot_road_mirage_narration.wav"
    with wave.open(str(audio), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(frames))
    with wave.open(str(audio), "rb") as wf:
        duration = wf.getnframes() / wf.getframerate()
    (OUT / "hot_road_mirage_scene_starts.json").write_text(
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
    (OUT / "hot_road_mirage.srt").write_text("\n".join(lines), encoding="utf8")


def build():
    audio, starts, duration = make_audio()
    if not 30.0 <= duration <= 45.0:
        raise RuntimeError(f"audio duration {duration:.3f}s is outside 30-45s")
    make_srt(starts, duration)
    ends = list(starts[1:]) + [duration]
    final_at = starts[5] + 2.0
    assert starts[5] < final_at < duration
    final_card = OUT / "hot_road_mirage_overlay7.png"
    draw_scene_image(FINAL_CARD, final_card)
    lines = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"hot_road_mirage_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        if i + 1 < len(SCENES):
            lines += [f"file '{img}'", f"duration {ends[i] - starts[i]:.3f}"]
        else:
            lines += [f"file '{img}'", f"duration {final_at - starts[i]:.3f}",
                      f"file '{final_card}'", f"duration {ends[i] - final_at:.3f}"]
    lines.append(f"file '{final_card}'")
    (OUT / "hot_road_mirage_list.txt").write_text("\n".join(lines), encoding="utf8")

    bgm = ROOT / "assets" / "bgm_maou" / "maou_bgm_piano12.mp3"
    final = OUT / "hot_road_mirage_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0",
        "-i", str(OUT / "hot_road_mirage_list.txt"),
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
