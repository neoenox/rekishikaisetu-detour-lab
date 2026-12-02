"""Build the Short: What Really Happens Inside a Thunderstorm.
AI-generated background per scene (FreeVideo / MiniMax H3), serialized with RAM guard.
Overlays: heading cards, source labels, two-line keyword captions, arrows.
Voice: Kokoro af_heart (Apache 2.0). Music: 魔王魂 Piano 12.
"""
import json
import subprocess
import sys
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from detour_ffmpeg import ffmpeg as _ffmpeg
FFMPEG = _ffmpeg()

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_storm_v2"
FV_OUTPUT = Path(r"E:\FreeVideo\runtime\ComfyUI\output")
W, H, FPS = 1080, 1920, 24

MODEL = ROOT / "assets" / "tts" / "kokoro" / "kokoro-v1.0.int8.onnx"
VOICES = ROOT / "assets" / "tts" / "kokoro" / "voices-v1.0.bin"
VOICE_NAME = "af_heart"
LANG = "en-us"
SPEED = 0.88

# One low-memory FreeVideo profile per scene: 320x576, 4 s, 4 steps, quality=fastest
AI_PROMPTS = [
    "A massive thunderstorm cloud towering into the stratosphere, dark anvil top spreading, "
    "overshooting tops bubbling, violent convection, cinematic lighting, 8k, photorealistic",
    "Inside a thunderstorm: powerful updraft core, warm moist air rocketing upward, "
    "condensing water droplets, turbulent motion, dramatic lighting, 8k, photorealistic",
    "Thunderstorm cloud top at 12-18 km altitude, anvil spreading at tropopause boundary, "
    "cirrus clouds fanning out, edge of space visible, 8k, photorealistic",
    "Supercell updraft at 160 km/h, spiraling air currents, hail suspended in violent wind, "
    "condensation funnel, intense atmospheric motion, 8k, photorealistic",
    "Lightning inside a storm cloud: brilliant electrical discharge, 20000°C plasma channel, "
    "ionized air glowing, branching arcs, thundercloud illuminated from within, 8k, photorealistic",
    "Thunderstorm dissipating: anvil remnant, rain shaft, mammatus clouds, "
    "calm after violence, atmospheric perspective, 8k, photorealistic",
]

AI_SEEDS = [20271201, 20271202, 20271203, 20271204, 20271205, 20271206]

# Scenes matching storm_cloud_script.md
SCENES = [
    # Scene 1: Opening contradiction
    dict(
        name="hook",
        heading="Not fluffy",
        sub="10,000 elephants' weight",
        src="Source: NOAA JetStream",
        captions=["Not fluffy", "10,000 elephants' weight"],
    ),
    # Scene 2: Direction — updrafts punch water up
    dict(
        name="updraft",
        heading="Updrafts punch water 12 km up",
        sub="",
        src="Source: NASA / NOAA",
        captions=["Updrafts punch water", "12 km up"],
    ),
    # Scene 3: Claim 1 — cloud top height
    dict(
        name="top",
        heading="Cloud top: 12–18 km",
        sub="",
        src="Source: NASA, NOAA",
        captions=["Cloud top: 12–18 km", "NASA, NOAA"],
    ),
    # Scene 4: Claim 2 — updraft speed
    dict(
        name="speed",
        heading="Updraft: 160 km/h",
        sub="",
        src="Source: NASA",
        captions=["Updraft: 160 km/h", "NASA"],
    ),
    # Scene 5: Claim 3 — lightning
    dict(
        name="lightning",
        heading="Lightning: 20,000 °C",
        sub="1 trillion watts",
        src="Source: NASA GHRC",
        captions=["Lightning: 20,000 °C", "1 trillion watts"],
    ),
    # Scene 6: Can/cannot say yet + close
    dict(
        name="final",
        heading="Violent column, not cotton",
        sub="Original paper: not checked",
        src="Source: NASA / NOAA",
        captions=["Violent column, not cotton", "What we can't say yet"],
    ),
]

NARRATIONS = [
    "A thunderstorm cloud is not fluffy. It holds the weight of ten thousand elephants.",
    "Inside, violent updrafts punch that water twelve kilometers up.",
    "NASA says storm tops reach twelve thousand meters. NOAA confirms twelve to eighteen kilometers.",
    "At the core, warm air rockets upward at one hundred sixty kilometers per hour.",
    "Lightning heats the air to twenty thousand degrees Celsius — three times the sun's surface. Each stroke peaks at one trillion watts.",
    "We can say: a storm cloud is a violent column, not a cotton ball. We cannot say yet: exactly how much charge separates in each flash, or why some storms spin up tornadoes and others don't. A thunderstorm cloud is not fluffy. It holds the weight of ten thousand elephants.",
]

BGM_PATH = ROOT / "assets" / "bgm_maou" / "maou_bgm_piano12.mp3"
BGM_VOLUME = "0.06"
LOUDNORM = "I=-14:TP=-1.5:LRA=11"


def font(size, variation):
    f = ImageFont.truetype("C:/Windows/Fonts/NotoSansJP-VF.ttf", size)
    f.set_variation_by_name(variation)
    return f


def fit_text(d, text, x, y, size, variation, fill, max_w, center=False, stroke=0):
    while size > 24:
        f = font(size, variation)
        bbox = d.textbbox((x, y), text, font=f, anchor="mm" if center else "lt")
        w = bbox[2] - bbox[0]
        if w <= max_w:
            d.text((x, y), text, font=f, fill=fill, anchor="mm" if center else "lt",
                   stroke_width=stroke, stroke_fill=(2, 18, 45, 255))
            return
        size -= 2
    f = font(24, variation)
    d.text((x, y), text, font=f, fill=fill, anchor="mm" if center else "lt",
           stroke_width=stroke, stroke_fill=(2, 18, 45, 255))


def make_overlay(scene, bg_path, out_path):
    """Draw heading card, source label, captions, and arrow on the AI background."""
    bg = Image.open(bg_path).convert("RGBA")
    if bg.size != (W, H):
        bg = bg.resize((W, H), Image.LANCZOS)

    # Darken bottom for caption legibility
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.rectangle([0, H - 480, W, H], fill=(0, 0, 0, 160))

    img = Image.alpha_composite(bg, shade)
    d = ImageDraw.Draw(img)

    # Heading card (top)
    d.rounded_rectangle([80, 120, W - 80, 260], radius=20, fill=(10, 30, 60, 220))
    fit_text(d, scene["heading"], W // 2, 190, 56, "Bold", (255, 255, 255, 255), W - 160, center=True, stroke=2)

    # Source label (bottom-left)
    fit_text(d, scene["src"], 100, H - 100, 28, "Regular", (200, 220, 255, 230), W - 200, stroke=1)

    # Two-line keyword captions (bottom)
    cap_y = H - 320
    for i, line in enumerate(scene["captions"]):
        fit_text(d, line, W // 2, cap_y + i * 80, 44, "Medium", (255, 255, 255, 255), W - 120, center=True, stroke=2)

    # Scene-specific arrow/annotation
    if scene["name"] == "hook":
        # Downward arrow: weight pressing down
        d.line([(W // 2, 350), (W // 2, 650)], fill=(255, 200, 150, 230), width=12)
        d.polygon([(W // 2, 650), (W // 2 - 20, 610), (W // 2 + 20, 610)], fill=(255, 200, 150, 230))
        fit_text(d, "weight", W // 2 + 40, 600, 32, "Regular", (255, 200, 150, 230), 200, stroke=1)
    elif scene["name"] == "updraft":
        # Upward arrow: updraft
        d.line([(W // 2, 1400), (W // 2, 800)], fill=(120, 220, 255, 235), width=14)
        d.polygon([(W // 2, 800), (W // 2 - 24, 850), (W // 2 + 24, 850)], fill=(120, 220, 255, 235))
        fit_text(d, "160 km/h", W // 2 + 50, 900, 38, "Bold", (255, 240, 180, 255), 250, stroke=2)
    elif scene["name"] == "top":
        # Horizontal arrow: anvil spreading
        d.line([(200, 600), (W - 200, 600)], fill=(120, 220, 255, 235), width=10)
        d.polygon([(W - 200, 600), (W - 240, 580), (W - 240, 620)], fill=(120, 220, 255, 235))
        fit_text(d, "anvil", W - 280, 550, 34, "Medium", (200, 235, 255, 245), 200, center=True, stroke=1)
    elif scene["name"] == "speed":
        # Vertical speed line
        d.line([(W // 2, 1300), (W // 2, 480)], fill=(255, 255, 255, 90), width=8)
        fit_text(d, "160 km/h", W // 2 + 50, 900, 48, "Bold", (255, 240, 180, 255), 300, stroke=2)
    elif scene["name"] == "lightning":
        # Lightning bolt
        bolt = [(W // 2, 500), (W // 2 - 60, 700), (W // 2 + 20, 700),
                (W // 2 - 100, 1100), (W // 2 + 40, 1100), (W // 2 - 20, 1400)]
        for i in range(len(bolt) - 1):
            d.line([bolt[i], bolt[i + 1]], fill=(255, 255, 100, 255), width=10)
        fit_text(d, "20,000 °C", W // 2 + 80, 800, 38, "Bold", (255, 255, 100, 255), 300, stroke=2)
    elif scene["name"] == "final":
        # Calm arrow down
        d.line([(W // 2, 1180), (W // 2, 760)], fill=(120, 220, 255, 235), width=10)
        d.polygon([(W // 2, 760), (W // 2 - 18, 800), (W // 2 + 18, 800)], fill=(120, 220, 255, 235))
        fit_text(d, "cloud stays", W // 2 + 40, 700, 36, "Medium", (255, 245, 210, 250), 250, stroke=1)

    img.save(out_path)


def wav_duration(path):
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / w.getframerate()


def synth_scene(text, wav_path):
    import soundfile as sf
    from kokoro_onnx import Kokoro

    kokoro = Kokoro(str(MODEL), str(VOICES))
    samples, sr = kokoro.create(text, voice=VOICE_NAME, lang=LANG, speed=SPEED)
    sf.write(str(wav_path), samples, sr, subtype="PCM_16")


def make_audio():
    wavs = []
    for i, text in enumerate(NARRATIONS):
        wav_path = OUT / f"storm_cloud_scene{i + 1}.wav"
        synth_scene(text, wav_path)
        wavs.append(wav_path)

    # Concatenate WAVs directly in Python (like build_cloud_float.py)
    frames, starts = [], []
    acc = 0.0
    gap = 0.2
    tail = 1.0
    for i, wp in enumerate(wavs):
        with wave.open(str(wp), "rb") as w:
            rate = w.getframerate()
            dur = w.getnframes() / rate
            frames.append(w.readframes(w.getnframes()))
        starts.append(acc)
        acc += dur
        if i < len(wavs) - 1:
            frames.append(b"\x00\x00" * int(rate * gap))
            acc += gap
    frames.append(b"\x00\x00" * int(rate * tail))
    acc += tail

    narration_wav = OUT / "storm_cloud_narration.wav"
    with wave.open(str(narration_wav), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(frames))

    total_duration = acc
    return narration_wav, starts, total_duration


def make_srt(starts, duration):
    ends = [starts[i + 1] - 0.1 for i in range(len(starts) - 1)] + [duration - 0.1]
    lines = []
    for i, (text, st, en) in enumerate(zip(NARRATIONS, starts, ends)):
        lines.append(str(i + 1))
        lines.append(f"{stamp(st)} --> {stamp(en)}")
        lines.append(text)
        lines.append("")
    (OUT / "storm_cloud.srt").write_text("\n".join(lines), encoding="utf8")


def stamp(t):
    ms = int(round(t * 1000))
    h = ms // 3600000
    m = (ms % 3600000) // 60000
    s = (ms % 60000) // 1000
    ms = ms % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def extract_frames_from_generated():
    """Extract one frame per scene from the generated AI clips using the generation record."""
    AI_BG.mkdir(parents=True, exist_ok=True)
    record_path = AI_BG / "generation_record.json"
    if not record_path.exists():
        raise FileNotFoundError(f"Generation record not found: {record_path}")
    record = json.loads(record_path.read_text(encoding="utf8"))
    for entry in record.get("entries", []):
        idx = entry.get("index")
        clip_path = entry.get("clip")
        if not idx or not clip_path:
            continue
        clip = Path(clip_path)
        if not clip.exists():
            raise FileNotFoundError(f"Generated clip for scene {idx} not found: {clip}")
        target = AI_BG / f"bg{idx}.png"
        cmd = [str(FFMPEG), "-y", "-ss", "1.0", "-i", str(clip),
               "-frames:v", "1", "-vf", "scale=1080:1920", str(target)]
        subprocess.run(cmd, check=True, capture_output=True)
        print(f"EXTRACTED bg{idx} from {clip} at 1.0s")


def build():
    # Import background generator
    sys.path.insert(0, str(ROOT))
    from background_generator import generate_backgrounds

    print("=== Generating AI backgrounds (serialized, RAM guard) ===")
    generate_backgrounds(
        prompts=AI_PROMPTS,
        seeds=AI_SEEDS,
        output_dir=AI_BG,
        ffmpeg=str(FFMPEG),
        fallback_pool=None,  # no fallback pool; fail if generation fails
        frame_seconds=1.0,
    )

    print("=== Extracting frames ===")
    extract_frames_from_generated()

    print("=== Verifying distinct backgrounds ===")
    from check_backgrounds import assert_distinct_backgrounds
    frames = [AI_BG / f"bg{i}.png" for i in range(1, 7)]
    assert_distinct_backgrounds(frames)

    print("=== Synthesizing narration ===")
    narration_wav, starts, duration = make_audio()

    print("=== Creating overlays ===")
    overlay_paths = []
    for i, scene in enumerate(SCENES):
        overlay_path = OUT / f"storm_cloud_overlay{i + 1}.png"
        make_overlay(scene, AI_BG / f"bg{i + 1}.png", overlay_path)
        overlay_paths.append(overlay_path)

    print("=== Assembling video ===")
    # Image concat with per-scene durations
    list_file = OUT / "storm_cloud_list.txt"
    with list_file.open("w", encoding="utf8") as f:
        for i, ov in enumerate(overlay_paths):
            dur = starts[i + 1] - starts[i] if i + 1 < len(starts) else duration - starts[i]
            f.write(f"file '{ov}'\nduration {dur:.6f}\n")
        f.write(f"file '{overlay_paths[-1]}'\n")

    concat_video = OUT / "storm_cloud_concat.mp4"
    cmd = [
        str(FFMPEG), "-y", "-f", "concat", "-safe", "0",
        "-i", str(list_file),
        "-vf", f"fps={FPS},scale={W}:{H}",
        "-c:v", "libx264", "-preset", "slow", "-crf", "18",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        str(concat_video)
    ]
    subprocess.run(cmd, check=True, capture_output=True)

    print("=== Mixing audio (narration + BGM) ===")
    final = OUT / "storm_cloud_fv.mp4"
    cmd = [
        str(FFMPEG), "-y",
        "-i", str(concat_video),
        "-i", str(narration_wav),
        "-i", str(BGM_PATH),
        "-filter_complex",
        f"[1:a][2:a]amix=inputs=2:duration=first:dropout_transition=2,"
        f"loudnorm={LOUDNORM}[aout]",
        "-map", "0:v", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-shortest", str(final)
    ]
    subprocess.run(cmd, check=True, capture_output=True)

    print("=== Writing metadata ===")
    (OUT / "storm_cloud_scene_starts.json").write_text(json.dumps(starts), encoding="utf8")
    make_srt(starts, duration)

    # Duration check
    if not (30 <= duration <= 45):
        raise RuntimeError(f"duration {duration:.3f}s outside 30-45s")

    print(f"DONE: {final} ({duration:.3f}s)")
    print("SCENE_STARTS:", [f"{s:.3f}" for s in starts])


if __name__ == "__main__":
    if "--generate-bg" in sys.argv:
        sys.path.insert(0, str(ROOT))
        from background_generator import generate_backgrounds
        generate_backgrounds(
            prompts=AI_PROMPTS,
            seeds=AI_SEEDS,
            output_dir=AI_BG,
            ffmpeg=str(FFMPEG),
            fallback_pool=ROOT / "assets" / "ai_storm",  # use pre-vetted pool from previous build
            frame_seconds=1.0,
        )
    else:
        build()