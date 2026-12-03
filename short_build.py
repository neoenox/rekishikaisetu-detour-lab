"""Standard implementation for The Detour Lab Short builds.

This is the ONE place that owns the episode pipeline shared by every
``build_<slug>.py``: fonts and text fitting, the overlay card, Kokoro
narration + WAV join, SRT timing, scene render (moving AI clip + overlay),
concat list, and the final narration+BGM mux with loudness normalization.

Per-episode scripts keep only episode data (``SCENES``, ``AI_PROMPTS``,
``AI_SEEDS``) and any custom annotation drawing, then call these helpers.
Change the pipeline here, not in twenty scripts (ENTROPY_ADR.md ADR-001).

Background rule (SPEC.md §4): the background layer is the moving clip
``clipN.mp4``; ``bgN.png`` is only the sample frame for the distinctness
gate. ``check_background_gate`` enforces both.
"""
import functools
import json
import subprocess
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
W, H, FPS = 1080, 1920, 24

FONT_PATH = "C:/Windows/Fonts/NotoSansJP-VF.ttf"  # channel.toml [fonts]
BGM_PATH = ROOT / "assets" / "bgm_maou" / "maou_bgm_piano12.mp3"
KOKORO_MODEL = ROOT / "assets" / "tts" / "kokoro" / "kokoro-v1.0.int8.onnx"
KOKORO_VOICES = ROOT / "assets" / "tts" / "kokoro" / "voices-v1.0.bin"
VOICE_NAME = "af_heart"   # channel.toml [voice]
LANG = "en-us"

SCENE_GAP = 0.2    # seconds of silence between scene WAVs
TAIL_SILENCE = 1.0  # trailing silence after the last scene
BGM_VOLUME = 0.06  # 魔王魂 Piano 12 under the narration (ADR-003)


@functools.lru_cache(maxsize=1)
def ffmpeg():
    from detour_ffmpeg import ffmpeg as _ffmpeg
    return _ffmpeg()


# ---------- fonts and overlay card ----------

def font(size, variation):
    f = ImageFont.truetype(FONT_PATH, size)
    f.set_variation_by_name(variation)
    return f


def fit_text(d, text, x, y, size, variation, fill, max_w, center=False, stroke=0):
    """Draw text, shrinking the size until it fits max_w pixels."""
    while size > 24:
        f = font(size, variation)
        if d.textbbox((0, 0), text, font=f)[2] <= max_w:
            break
        size -= 2
    f = font(size, variation)
    xx = x + (max_w - d.textbbox((0, 0), text, font=f)[2]) // 2 if center else x
    d.text((xx, y), text, font=f, fill=fill,
           stroke_width=stroke, stroke_fill=(2, 18, 45, 255))


def arrow(d, p1, p2, color, width=12, head=26):
    """Annotation arrow drawn on the transparent overlay (not the background)."""
    d.line([p1, p2], fill=color, width=width)
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    length = max(1.0, (dx * dx + dy * dy) ** 0.5)
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    for s in (-1, 1):
        q = (p2[0] - ux * head + s * px * head * 0.55,
             p2[1] - uy * head + s * py * head * 0.55)
        d.line([p2, q], fill=color, width=width)


def overlay_base():
    """Transparent overlay with the standard dark shade (SPEC.md §4 overlay)."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shade = Image.new("RGBA", (W, H), (4, 16, 38, 66))
    return Image.alpha_composite(img, shade)


def draw_scene_overlay(scene, path, draw=None):
    """Canonical overlay card for one scene.

    scene keys: ``big`` (heading), ``sub`` (sub-heading), ``src`` (source
    label), ``captions`` (up to two keyword lines). ``draw`` is an optional
    callback ``draw(d)`` for episode-specific annotations; it runs on the
    shaded overlay before the cards are drawn.
    """
    img = overlay_base()
    d = ImageDraw.Draw(img, "RGBA")
    if draw is not None:
        draw(d)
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


# ---------- narration ----------

def wav_duration(path):
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / w.getframerate()


def synth_scene(text, wav_path, *, model=KOKORO_MODEL, voices=KOKORO_VOICES,
                voice=VOICE_NAME, lang=LANG, speed=0.9):
    """Kokoro af_heart (Apache 2.0, SPEC.md §5) → mono PCM16 wav."""
    import soundfile as sf
    from kokoro_onnx import Kokoro
    samples, sr = Kokoro(str(model), str(voices)).create(
        text, voice=voice, lang=lang, speed=speed)
    sf.write(str(wav_path), samples, sr, subtype="PCM_16")


def join_wavs(wavs, out_path, gap=SCENE_GAP, tail=TAIL_SILENCE):
    """Join scene WAVs with silence gaps; return (scene_starts, duration)."""
    frames, starts = [], []
    acc = 0.0
    rate = None
    for i, p in enumerate(wavs):
        with wave.open(str(p), "rb") as w:
            rate = w.getframerate()
            dur = w.getnframes() / rate
            frames.append(w.readframes(w.getnframes()))
        starts.append(acc)
        acc += dur
        if i < len(wavs) - 1:
            frames.append(b"\x00\x00" * int(rate * gap))
            acc += gap
    frames.append(b"\x00\x00" * int(rate * tail))
    with wave.open(str(out_path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(frames))
    return starts, wav_duration(out_path)


def make_narration(scenes, slug, out_dir=OUT, *, speed=0.9, gap=SCENE_GAP,
                   tail=TAIL_SILENCE, model=KOKORO_MODEL, voices=KOKORO_VOICES,
                   voice=VOICE_NAME, lang=LANG, reuse=True):
    """Synthesize one wav per scene (skipped when reuse and file exists),
    join them, and write ``<slug>_scene_starts.json``.

    Returns ``(audio_path, scene_starts, audio_duration)``.
    """
    out_dir = Path(out_dir)
    wavs = []
    for i, scene in enumerate(scenes, 1):
        wav = out_dir / f"{slug}_scene{i}.wav"
        if not (reuse and wav.exists()):
            synth_scene(scene["narr"], wav, model=model, voices=voices,
                        voice=voice, lang=lang, speed=speed)
        wavs.append(wav)
    audio = out_dir / f"{slug}_narration.wav"
    starts, duration = join_wavs(wavs, audio, gap=gap, tail=tail)
    (out_dir / f"{slug}_scene_starts.json").write_text(
        json.dumps({"scene_starts": starts, "audio_duration": duration}),
        encoding="utf8")
    return audio, starts, duration


# ---------- subtitles and timing ----------

def stamp(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def write_srt(scenes, starts, duration, path, text_key="narr"):
    """Full-narration SRT timed from the actual audio (SPEC.md §2)."""
    ends = [starts[i + 1] - 0.1 for i in range(len(starts) - 1)] + [duration - 0.1]
    lines = []
    for i, scene in enumerate(scenes):
        lines += [str(i + 1), f"{stamp(starts[i])} --> {stamp(ends[i])}",
                  scene[text_key], ""]
    Path(path).write_text("\n".join(lines), encoding="utf8")


def scene_lengths(starts, duration):
    ends = list(starts[1:]) + [duration]
    return [ends[i] - starts[i] for i in range(len(starts))]


def check_lengths(lengths, lo=3.0, hi=9.0):
    """SPEC.md §2: 3–9 s per scene."""
    for i, length in enumerate(lengths, 1):
        if not lo <= length <= hi:
            raise RuntimeError(f"scene {i} length {length:.3f}s outside {lo}-{hi}s")


def check_duration(duration, lo=30.0, hi=45.0):
    """SPEC.md §2: Shorts are 30–45 s (25–28 s only for a recorded test)."""
    if not lo <= duration <= hi:
        raise RuntimeError(f"duration {duration:.3f}s outside {lo}-{hi}s")


def word_count(scenes):
    return sum(len(s["narr"].split()) for s in scenes)


# ---------- backgrounds, scenes, final mux ----------

def check_background_gate(bg_dir, count, *, ffmpeg=None):
    """SPEC.md §4 gate: bgN.png samples exist, are perceptually distinct,
    and every scene has its own moving clipN.mp4. Returns the clip paths."""
    from check_backgrounds import assert_distinct_backgrounds
    bg_dir = Path(bg_dir)
    frames = [bg_dir / f"bg{i}.png" for i in range(1, count + 1)]
    clips = [bg_dir / f"clip{i}.mp4" for i in range(1, count + 1)]
    missing = [str(p) for p in frames + clips if not p.is_file()]
    if missing:
        raise FileNotFoundError(
            "missing background assets (run --generate-bg first; a still "
            "frame cannot be a background, SPEC.md §4): " + ", ".join(missing))
    assert_distinct_backgrounds(frames)
    return clips


def render_scene(clip, overlay, length, out_path, *, ffmpeg=None, fps=FPS):
    """Composite one scene: moving AI clip under the transparent overlay."""
    ffmpeg = ffmpeg or globals()["ffmpeg"]()
    cmd = [
        ffmpeg, "-y", "-stream_loop", "-1", "-i", str(clip),
        "-i", str(overlay),
        "-filter_complex",
        f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
        f"fps={fps},trim=duration={length:.3f}[bg];[bg][1:v]overlay=0:0[v]",
        "-map", "[v]", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-r", str(fps), str(out_path),
    ]
    subprocess.run(cmd, check=True, capture_output=True)


def write_concat_list(video_paths, list_path):
    Path(list_path).write_text(
        "\n".join(f"file '{p}'" for p in video_paths), encoding="utf8")


def mux_final(list_path, audio, out_path, *, ffmpeg=None, bgm=BGM_PATH,
              bgm_volume=BGM_VOLUME, vf=None):
    """Concat scene videos, mix narration over BGM, loudness-normalize.

    Standard chain (ADR-003): narration full volume, BGM at bgm_volume,
    amix + loudnorm I=-14/TP=-1.5/LRA=11 + alimiter.
    """
    ffmpeg = ffmpeg or globals()["ffmpeg"]()
    cmd = [
        ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(list_path),
        "-i", str(audio), "-i", str(bgm),
        "-vf", vf or f"scale={W}:{H},fps={FPS}",
        "-filter_complex",
        f"[1:a]volume=1.0[narr];[2:a]volume={bgm_volume}[bg];"
        "[narr][bg]amix=inputs=2:duration=first:dropout_transition=0,"
        "loudnorm=I=-14:TP=-1.5:LRA=11,"
        "alimiter=limit=0.7:attack=5:release=50:level=0[mix]",
        "-map", "0:v:0", "-map", "[mix]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k", "-shortest", str(out_path),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    return Path(out_path)


def report_audio(scenes, starts, duration, lengths):
    print("WORDS", word_count(scenes))
    print("SCENE_STARTS", starts)
    print("SCENE_LENGTHS", [round(x, 3) for x in lengths])
    print("DURATION", duration)
