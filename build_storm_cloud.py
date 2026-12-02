"""Build the Short: what really happens inside a storm cloud.

Narration: local Kokoro-82M `af_heart`. The background layer must be moving AI-generated video: one distinct `clipN.mp4` per scene. The `bgN.png` files are only sample frames for the distinctness gate, never the on-screen background. The current `assets/ai_storm/bg1-6.png` come from one clip and fail the no-reuse audit, so a compliant rebuild needs distinct moving clips. Text and small arrows are transparent overlays, not the background. Music: 魔王魂 "Piano 12" at 0.06 volume.

Sources opened directly on 2026-11-28:
  UCAR Center for Science Education, Thunderstorms
      https://scied.ucar.edu/learning-zone/storms/thunderstorms
  NOAA / NWS JetStream, Updrafts in Action
      https://www.noaa.gov/jetstream/ll-updrafts
  NOAA / NWS JetStream, How much water is in that cloud?
      https://www.noaa.gov/jetstream/ll-h2ocontent
Script: out_en/storm_cloud_script.md
This cut is the single 25-28 s length test allowed by ASK_STUDIO_STRATEGY.md.
Replacement slot: 2027-03-01 21:30 JST (held pending the background rebuild). This build does not upload or schedule.
"""
import json
import sys
import subprocess
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from check_backgrounds import assert_distinct_backgrounds
from background_generator import generate_backgrounds

from detour_ffmpeg import ffmpeg as _ffmpeg
FFMPEG = _ffmpeg()

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_storm"
W, H, FPS = 1080, 1920, 24

MODEL = ROOT / "assets" / "tts" / "kokoro" / "kokoro-v1.0.int8.onnx"
VOICES = ROOT / "assets" / "tts" / "kokoro" / "voices-v1.0.bin"
VOICE_NAME = "af_heart"
LANG = "en-us"
SPEED = 0.88
STORM_PROMPTS = [
    "vertical 9:16 cinematic wide view of a dark supercell thundercloud over a flat prairie at dusk, a tiny distant person standing in the field, low horizon, dramatic blue-grey light, no text, no watermark",
    "vertical 9:16 extreme close-up of a turbulent dark cloud wall rotating above, heavy layers and a soft rain shaft, no ground, no people, no text, no watermark",
    "vertical 9:16 low-angle view looking straight up into a towering storm cloud column, broad grey updraft shape, faint lightning inside, no people, no text, no watermark",
    "vertical 9:16 storm base with a dense rain shaft falling over dark fields, distant hills, cool blue light, no people, no text, no watermark",
    "vertical 9:16 close-up of swelling cumulonimbus towers lit from behind by late sun, silver edges, deep shadows, no ground, no people, no text, no watermark",
    "vertical 9:16 cinematic fading supercell at twilight over an empty field, a tiny distant person at the edge of the frame, warm horizon glow, no text, no watermark",
]
STORM_SEEDS = [20271201, 20271202, 20271203, 20271204, 20271205, 20271206]

SCENES = [
    {"narr": "A supercell can look calm while its updraft reaches 280 kilometers per hour.",
     "big": "Calm cloud", "sub": "280 km/h inside", "src": "Source: UCAR",
     "kind": "calm", "captions": ["Calm cloud", "280 km/h inside"]},
    {"narr": "UCAR and NOAA name the updraft.",
     "big": "The updraft", "sub": "UCAR / NOAA", "src": "Source: both pages",
     "kind": "cell", "captions": ["The updraft", "UCAR / NOAA"]},
    {"narr": "UCAR says supercell updrafts can reach that speed.",
     "big": "280 km/h", "sub": "UCAR — supercell", "src": "Source: UCAR",
     "kind": "speed", "captions": ["280 km/h", "UCAR — supercell"]},
    {"narr": "NOAA says the updraft holds rain and hail up until it can no longer support them.",
     "big": "Held up", "sub": "NOAA JetStream", "src": "Source: NOAA",
     "kind": "hold", "captions": ["Held up", "NOAA JetStream"]},
    {"narr": "Wind holds water up. The amount inside is not in our sources. Calm outside, 280 kilometers per hour inside.",
     "big": "What we cannot say", "sub": "Water amount: not checked", "src": "Source: UCAR / NOAA",
     "kind": "summary", "captions": ["Wind holds water up", "Water amount: not in sources"]},
]
FINAL_CARD = {
    "big": "Calm cloud", "sub": "280 km/h inside", "src": "Source: UCAR / NOAA",
    "kind": "final", "captions": ["Calm cloud", "280 km/h inside"],
}


def font(size, variation):
    f = ImageFont.truetype("C:/Windows/Fonts/NotoSansJP-VF.ttf", size)
    f.set_variation_by_name(variation)
    return f


def fit_text(d, text, x, y, size, variation, fill, max_w, center=False, stroke=0):
    while size > 28:
        f = font(size, variation)
        if d.textbbox((0, 0), text, font=f)[2] <= max_w:
            break
        size -= 4
    f = font(size, variation)
    if center:
        x = (W - d.textbbox((0, 0), text, font=f)[2]) // 2
    d.text((x, y), text, font=f, fill=fill, stroke_width=stroke,
           stroke_fill=(2, 18, 45, 255))


def overlay_base():
    """Transparent overlay; the moving AI clip is the background layer (SPEC.md §4)."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shade = Image.new("RGBA", (W, H), (3, 18, 44, 60))
    return Image.alpha_composite(img, shade)


def ensure_scene_clips(count):
    """Each scene needs its own moving clip; bgN.png are only gate samples."""
    for i in range(1, count + 1):
        clip = AI_BG / f"clip{i}.mp4"
        if not clip.is_file():
            raise FileNotFoundError(
                f"missing moving AI background clip: {clip}. Run --generate-bg first; "
                "a still frame cannot be a background (SPEC.md §4)."
            )


def render_scene(clip_idx, length, overlay, scene_out):
    """Composite one scene's moving clip under its transparent text overlay."""
    clip = AI_BG / f"clip{clip_idx}.mp4"
    if not clip.is_file():
        raise FileNotFoundError(f"missing moving AI background clip: {clip}")
    cmd = [
        FFMPEG, "-y", "-stream_loop", "-1", "-i", str(clip),
        "-i", str(overlay),
        "-filter_complex",
        f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
        f"fps={FPS},trim=duration={length:.3f}[bg];[bg][1:v]overlay=0:0[v]",
        "-map", "[v]", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-r", str(FPS), str(scene_out),
    ]
    subprocess.run(cmd, check=True, capture_output=True)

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


def draw_calm(d):
    arrow(d, (540, 1180), (540, 760), (120, 220, 255, 235))
    arrow(d, (330, 1150), (360, 850), (110, 200, 245, 200), 8, 18)
    arrow(d, (750, 1150), (720, 850), (110, 200, 245, 200), 8, 18)
    d.rounded_rectangle([380, 620, 700, 760], radius=20, fill=(2, 18, 45, 225))
    fit_text(d, "280 km/h", 400, 660, 52, "Bold", (255, 240, 180, 255), 280)


def draw_cell(d):
    arrow(d, (390, 1230), (390, 620), (120, 220, 255, 235))
    arrow(d, (700, 620), (700, 1230), (255, 180, 150, 210))
    for x, y in [(300, 900), (340, 760), (470, 1000), (620, 830), (760, 1050)]:
        d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=(225, 245, 255, 230))
    fit_text(d, "warm, moist air", 120, 1300, 38, "Regular", (205, 235, 255, 245), 390)


def draw_speed(d):
    d.line([(540, 1320), (540, 480)], fill=(255, 255, 255, 90), width=8)
    for y in range(520, 1300, 130):
        d.line([(510, y), (570, y)], fill=(255, 255, 255, 140), width=5)
    arrow(d, (540, 1150), (540, 480), (255, 205, 120, 245), 16, 30)
    d.rounded_rectangle([300, 900, 780, 1030], radius=24, fill=(2, 18, 45, 225))
    fit_text(d, "280 km/h", 330, 930, 72, "Bold", (255, 240, 180, 255), 430)


def draw_hold(d):
    arrow(d, (540, 1300), (540, 620), (120, 220, 255, 235))
    for x, y, r in [(420, 760, 16), (650, 820, 12), (500, 940, 14),
                    (640, 1010, 18), (390, 1070, 11)]:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(230, 245, 255, 240))
    arrow(d, (250, 900), (250, 1160), (255, 170, 150, 225), 10, 22)
    fit_text(d, "weight", 130, 1190, 34, "Regular", (255, 195, 175, 245), 240)


def draw_summary(d):
    d.rounded_rectangle([100, 700, 500, 1110], radius=28, fill=(10, 60, 90, 220))
    d.rounded_rectangle([580, 700, 980, 1110], radius=28, fill=(55, 30, 55, 220))
    fit_text(d, "We can say", 130, 760, 46, "Bold", (220, 245, 255, 255), 330)
    fit_text(d, "Wind holds water up", 130, 860, 36, "Medium", (255, 255, 255, 245), 330)
    fit_text(d, "Not in sources", 610, 760, 46, "Bold", (255, 225, 210, 255), 340)
    fit_text(d, "Water amount", 610, 860, 36, "Medium", (255, 255, 255, 245), 340)


def draw_final(d):
    draw_calm(d)


DRAW = {"calm": draw_calm, "cell": draw_cell, "speed": draw_speed,
        "hold": draw_hold, "summary": draw_summary, "final": draw_final}


def draw_scene_image(scene, path):
    img = overlay_base()
    d = ImageDraw.Draw(img, "RGBA")
    DRAW[scene["kind"]](d)
    d.rounded_rectangle([70, 110, W - 70, 430], radius=36, fill=(2, 18, 45, 205))

    fit_text(d, scene["big"], 110, 150, 76, "Bold", (255, 255, 255, 255), 880, stroke=3)
    fit_text(d, scene["sub"], 110, 270, 42, "Regular", (205, 230, 255, 255), 880, stroke=3)
    fit_text(d, scene["src"], 110, 350, 32, "Regular", (160, 200, 240, 255), 880, stroke=3)
    d.rectangle([0, 1400, W, 1660], fill=(0, 10, 30, 215))
    y = 1440
    for line in scene["captions"][:2]:
        fit_text(d, line, 0, y, 58, "Medium", (255, 255, 255, 255), 1000, center=True, stroke=3)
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
        wav = OUT / f"storm_cloud_scene{i}.wav"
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
    audio = OUT / "storm_cloud_narration.wav"
    with wave.open(str(audio), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(frames))
    with wave.open(str(audio), "rb") as wf:
        duration = wf.getnframes() / wf.getframerate()
    (OUT / "storm_cloud_scene_starts.json").write_text(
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
    (OUT / "storm_cloud.srt").write_text("\n".join(lines), encoding="utf8")


def generate_background():
    """Generate six distinct moving AI clips and their gate sample frames."""
    entries = generate_backgrounds(STORM_PROMPTS, STORM_SEEDS, AI_BG, FFMPEG)
    print("BACKGROUND_CLIPS", [str(AI_BG / f"clip{i}.mp4") for i in range(1, 7)])
    print("GENERATION_RECORD", str(AI_BG / "generation_record.json"))
    return entries


def build():
    assert_distinct_backgrounds([AI_BG / f"bg{i}.png" for i in range(1, 7)])
    ensure_scene_clips(6)
    audio, starts, duration = make_audio()
    make_srt(starts, duration)
    ends = list(starts[1:]) + [duration]
    final_at = starts[4] + 1.8
    assert starts[4] < final_at < duration
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"storm_cloud_overlay{i + 1}.png"
        draw_scene_image(scene, overlay)
        scene_out = OUT / f"storm_cloud_scene{i + 1}.mp4"
        if i + 1 < len(SCENES):
            render_scene(i + 1, ends[i] - starts[i], overlay, scene_out)
        else:
            render_scene(i + 1, final_at - starts[i], overlay, scene_out)
            final_overlay = OUT / "storm_cloud_overlay6.png"
            draw_scene_image(FINAL_CARD, final_overlay)
            final_scene = OUT / "storm_cloud_scene6.mp4"
            render_scene(6, ends[i] - final_at, final_overlay, final_scene)
            scene_videos.append(final_scene)
        scene_videos.append(scene_out)
    lines = [f"file '{p}'" for p in scene_videos]
    (OUT / "storm_cloud_list.txt").write_text("\n".join(lines), encoding="utf8")

    bgm = ROOT / "assets" / "bgm_maou" / "maou_bgm_piano12.mp3"
    final = OUT / "storm_cloud_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "storm_cloud_list.txt"),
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
    words = sum(len(s["narr"].split()) for s in SCENES)
    print("VIDEO", final)
    print("WORDS", words)
    print("SCENE_STARTS", starts)
    print("DURATION", duration)
    print("FINAL_CARD_AT", final_at)


if __name__ == "__main__":
    if "--generate-bg" in sys.argv:
        generate_background()
    else:
        build()
