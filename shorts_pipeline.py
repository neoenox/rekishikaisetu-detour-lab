"""Canonical Shorts build pipeline — the single implementation to reuse.

Every ``build_*.py`` episode script keeps only its own data (SCENES, prompts,
draw_* functions, background assets). Narration timing, SRT, overlay chrome,
scene validation, concat lists and the final audio mix all live here so a
concept change (voice, caption style, BGM level, loudness target) is made
once. See ``entropy/AUTHORITY.md`` for "which to use when" and
``entropy/ADR.md`` for the decisions behind the constants below.

Do not copy these functions back into a build script; import them instead.
``tests/test_architecture.py`` fails when a non-legacy ``build_*.py`` defines
them locally.
"""
import json
import sys
import wave
from array import array
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"

# --- Format constants (SPEC.md §2) -----------------------------------------
W, H, FPS = 1080, 1920, 24
SCENE_MIN_S, SCENE_MAX_S = 3.0, 9.0
DURATION_MIN_S, DURATION_MAX_S = 30.0, 45.0

# --- Voice (SPEC.md §5, channel.toml) --------------------------------------
MODEL = ROOT / "assets" / "tts" / "kokoro" / "kokoro-v1.0.int8.onnx"
VOICES = ROOT / "assets" / "tts" / "kokoro" / "voices-v1.0.bin"
VOICE_NAME = "af_heart"
LANG = "en-us"
SPEED = 0.88
NARRATION_GAP_S = 0.2
NARRATION_TAIL_S = 1.0

# --- Audio mix (ADR-0002) ---------------------------------------------------
BGM = ROOT / "assets" / "bgm_maou" / "maou_bgm_piano12.mp3"
BGM_VOLUME = 0.06
LOUDNORM = "I=-14:TP=-1.5:LRA=11"
LIMITER = "alimiter=limit=0.7:attack=5:release=50:level=0"

# --- Overlay chrome (SPEC.md §2: keywords only, max two lines) --------------
FONT_FILE = "C:/Windows/Fonts/NotoSansJP-VF.ttf"
FOOTER_TEXT = "THE DETOUR LAB"
PANEL_TOP = (70, 110, W - 70, 430)
PANEL_LOWER = (70, 470, W - 70, 750)
CAPTION_STRIP = (0, 1400, W, 1660)
CAPTION_Y, CAPTION_STEP, CAPTION_MAX_W = 1440, 72, 1000
CAPTION_FONT_SIZE = 58
FOOTER_POS = (70, 1875)

YTKIT_DIR = r"E:\yt-shorts-kit"

_kokoro = None


def ensure_ytkit():
    """Make ``import ytkit`` work; the shared kit lives outside this repo."""
    if YTKIT_DIR not in sys.path:
        sys.path.insert(0, YTKIT_DIR)


def font(size, variation="Regular"):
    f = ImageFont.truetype(FONT_FILE, size)
    f.set_variation_by_name(variation)
    return f


def fit_text(d, text, x, y, size, variation, fill, max_w, center=False, stroke=0):
    """Draw text, shrinking the point size until it fits ``max_w`` pixels."""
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
    """Straight arrow from ``p1`` to ``p2`` with a two-stroke head."""
    d.line([p1, p2], fill=color, width=width)
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    length = max(1.0, (dx * dx + dy * dy) ** 0.5)
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    for s in (-1, 1):
        q = (p2[0] - ux * head + s * px * head * 0.55,
             p2[1] - uy * head + s * py * head * 0.55)
        d.line([p2, q], fill=color, width=width)


def draw_chrome(d, big, sub, src, captions, panel="top"):
    """Heading panel + two-line keyword captions + footer (SPEC.md §2).

    ``panel`` is ``"top"`` (default, y 110-430) or ``"lower"`` (y 470-750) for
    episodes whose custom art occupies the top of the frame. Text positions
    are anchored to the panel so both layouts share one style.
    """
    x0, y0, x1, y1 = PANEL_LOWER if panel == "lower" else PANEL_TOP
    d.rounded_rectangle([x0, y0, x1, y1], radius=36, fill=(2, 18, 45, 212))
    fit_text(d, big, x0 + 40, y0 + 40, 76, "Bold", (255, 255, 255, 255),
             x1 - x0 - 60, stroke=3)
    fit_text(d, sub, x0 + 40, y0 + 160, 40, "Regular", (205, 230, 255, 255),
             x1 - x0 - 60, stroke=3)
    fit_text(d, src, x0 + 40, y0 + 238, 32, "Regular", (160, 200, 240, 255),
             x1 - x0 - 60, stroke=3)
    sx0, sy0, sx1, sy1 = CAPTION_STRIP
    d.rectangle([sx0, sy0, sx1, sy1], fill=(0, 10, 30, 215))
    y = CAPTION_Y
    for line in captions[:2]:
        fit_text(d, line, 0, y, CAPTION_FONT_SIZE, "Medium",
                 (255, 255, 255, 255), CAPTION_MAX_W, center=True, stroke=3)
        y += CAPTION_STEP
    d.text(FOOTER_POS, FOOTER_TEXT, font=font(32, "Regular"),
           fill=(255, 255, 255, 255))


def chrome_png(big, sub, src, captions, path, panel="top", size=(W, H)):
    """Transparent overlay PNG with only the chrome (older clip-background
    builds overlay this on video instead of drawing it on an AI still)."""
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    draw_chrome(ImageDraw.Draw(img, "RGBA"), big, sub, src, captions,
                panel=panel)
    img.save(path)


# --- Narration (Kokoro TTS -> timed WAVs -> SRT) ----------------------------

def kokoro():
    """Lazily construct the Kokoro engine once per process."""
    global _kokoro
    if _kokoro is None:
        from kokoro_onnx import Kokoro
        _kokoro = Kokoro(str(MODEL), str(VOICES))
    return _kokoro


def synth_scene(text, wav_path, voice=VOICE_NAME, lang=LANG, speed=SPEED,
                model=None, voices=None):
    """Synthesize one scene's narration to a 16-bit mono WAV."""
    import soundfile as sf
    if model is None:
        engine = kokoro()
    else:
        from kokoro_onnx import Kokoro
        engine = Kokoro(str(model), str(voices))
    samples, sr = engine.create(text, voice=voice, lang=lang, speed=speed)
    sf.write(str(wav_path), samples, sr, subtype="PCM_16")


def wav_duration(path):
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / w.getframerate()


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
    """Pad or truncate ``samples`` to exactly ``frames`` sample frames."""
    if len(samples) < frames:
        return samples + array("h", [0]) * (frames - len(samples))
    return samples[:frames]


def assemble_audio(wav_paths, slug, out_dir=OUT, gap=NARRATION_GAP_S,
                   tail=NARRATION_TAIL_S, preserve=False):
    """Join scene WAVs with ``gap`` seconds of silence and a ``tail`` second
    end pad. Writes ``<slug>_narration.wav`` and
    ``<slug>_scene_starts.json``; returns ``(audio_path, starts, duration)``.

    With ``preserve=True`` and an existing ``<slug>_scene_starts.json``, the
    previous scene starts and total duration are kept and each piece is fit
    into its old span — used when one scene's narration was re-worded after
    review and the reviewed timings must not shift.
    """
    out_dir = Path(out_dir)
    wavs = [Path(p) for p in wav_paths]
    pieces, rate = [], None
    for p in wavs:
        with wave.open(str(p), "rb") as w:
            rate = w.getframerate()
            pieces.append(array("h", w.readframes(w.getnframes())))

    starts_path = out_dir / f"{slug}_scene_starts.json"
    old = None
    if preserve and starts_path.exists():
        old = json.loads(starts_path.read_text(encoding="utf8"))

    if old is None:
        starts, acc = [], 0.0
        for piece in pieces:
            starts.append(acc)
            acc += len(piece) / rate + gap
        duration = acc - gap + tail
    else:
        starts = [float(t) for t in old["scene_starts"]]
        duration = float(old["audio_duration"])

    frames = []
    for i, piece in enumerate(pieces):
        span = ((starts[i + 1] - starts[i] - gap) if i < len(pieces) - 1
                else (duration - starts[i] - tail))
        fitted = fit_to_frames(piece, rate, int(round(span * rate)))
        with wave.open(str(wavs[i]), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(rate)
            w.writeframes(fitted.tobytes())
        frames.append(fitted)
        if i < len(pieces) - 1:
            frames.append(array("h", [0]) * int(rate * gap))
    frames.append(array("h", [0]) * int(rate * tail))

    audio = out_dir / f"{slug}_narration.wav"
    with wave.open(str(audio), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(piece.tobytes() for piece in frames))
    with wave.open(str(audio), "rb") as wf:
        real_duration = wf.getnframes() / wf.getframerate()
    starts_path.write_text(
        json.dumps({"scene_starts": starts, "audio_duration": real_duration}),
        encoding="utf8")
    return audio, starts, real_duration


def make_audio(scenes, slug, out_dir=OUT, force=False, trim=True,
               preserve=False, voice=VOICE_NAME, lang=LANG, speed=SPEED,
               **synth_kwargs):
    """Synthesize (unless the WAV already exists and ``force`` is false) each
    scene's ``scene["narr"]``, then assemble the narration track.

    ``synth_kwargs`` are forwarded to :func:`synth_scene` (e.g. a per-episode
    ``speed`` or alternate ``voice``). ``preserve`` is forwarded to
    :func:`assemble_audio` so re-worded scenes keep their reviewed timings.
    """
    out_dir = Path(out_dir)
    wavs = []
    for i, scene in enumerate(scenes, 1):
        wav = out_dir / f"{slug}_scene{i}.wav"
        if force or not wav.exists():
            synth_scene(scene["narr"], wav, voice=voice, lang=lang,
                        speed=speed, **synth_kwargs)
            if trim:
                trim_leading_silence(wav)
        wavs.append(wav)
    return assemble_audio(wavs, slug, out_dir=out_dir, preserve=preserve)


def stamp(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def srt_text(scenes, starts, duration):
    """Full-narration SRT body (SPEC.md §2 accessibility document)."""
    ends = [starts[i + 1] - 0.1 for i in range(len(starts) - 1)] + [duration - 0.1]
    lines = []
    for i, scene in enumerate(scenes):
        lines += [str(i + 1), f"{stamp(starts[i])} --> {stamp(ends[i])}",
                  scene["narr"], ""]
    return "\n".join(lines)


def make_srt(scenes, starts, duration, path):
    Path(path).write_text(srt_text(scenes, starts, duration), encoding="utf8")


# --- Timing validation and concat lists -------------------------------------

def scene_lengths(starts, duration):
    ends = list(starts[1:]) + [duration]
    return [ends[i] - starts[i] for i in range(len(starts))]


def check_scene_lengths(starts, duration, min_s=SCENE_MIN_S, max_s=SCENE_MAX_S,
                        include_last=True):
    """Return per-scene lengths; raise RuntimeError outside ``min_s``-``max_s``.

    ``include_last=False`` checks only the spans between consecutive scene
    starts (the final card's tail is exempt), matching builds whose last
    scene intentionally runs longer.
    """
    lengths = scene_lengths(starts, duration)
    checked = lengths if include_last else lengths[:-1]
    for i, length in enumerate(checked, 1):
        if not min_s <= length <= max_s:
            raise RuntimeError(
                f"scene {i} length {length:.3f}s outside {min_s}-{max_s}s")
    return lengths


def check_duration(duration, min_s=DURATION_MIN_S, max_s=DURATION_MAX_S):
    if not min_s <= duration <= max_s:
        raise RuntimeError(f"duration {duration:.3f}s outside {min_s}-{max_s}s")


def write_concat_list(entries, path):
    """Write a concat-demuxer list. ``entries`` is a list of
    ``(file_path, duration_seconds_or_None)``; a ``duration`` line follows
    each entry that has one. The caller repeats the final file itself when the
    demuxer needs the last frame held (still-image endings)."""
    lines = []
    for file_path, duration in entries:
        lines.append(f"file '{file_path}'")
        if duration is not None:
            lines.append(f"duration {duration:.3f}")
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf8")


# --- Final audio mix ---------------------------------------------------------

def audio_mix_filter(bgm_volume=BGM_VOLUME, loudnorm=LOUDNORM, limiter=LIMITER):
    """Canonical ``-filter_complex`` audio chain: narration at unity, BGM at
    ``bgm_volume``, mix to first input's length, loudness-normalize and
    limit. Inputs: ``0`` video, ``1`` narration WAV, ``2`` BGM."""
    return (f"[1:a]volume=1.0[narr];[2:a]volume={bgm_volume}[bg];"
            f"[narr][bg]amix=inputs=2:duration=first:dropout_transition=0,"
            f"loudnorm={loudnorm},{limiter}[mix]")


# --- ffmpeg, overlays, scene render, final mux -------------------------------

import functools
import subprocess


@functools.lru_cache(maxsize=1)
def ffmpeg():
    """ffmpeg executable via detour_ffmpeg → ytkit.ffmpeg_tools."""
    from detour_ffmpeg import ffmpeg as _ffmpeg
    return _ffmpeg()


def overlay_base():
    """Transparent overlay with the standard dark shade (SPEC.md §4 overlay)."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shade = Image.new("RGBA", (W, H), (4, 16, 38, 66))
    return Image.alpha_composite(img, shade)


def scene_overlay_png(scene, path, draw=None, panel="top"):
    """Full transparent overlay for one scene: optional episode annotations
    ``draw(d)`` first, then the canonical chrome (heading panel, two-line
    keyword captions, footer). ``scene`` needs big/sub/src/captions."""
    img = overlay_base()
    d = ImageDraw.Draw(img, "RGBA")
    if draw is not None:
        draw(d)
    draw_chrome(d, scene["big"], scene["sub"], scene["src"],
                scene["captions"], panel=panel)
    img.save(path)


def word_count(scenes):
    return sum(len(s["narr"].split()) for s in scenes)


def report_audio(scenes, starts, duration, lengths):
    print("WORDS", word_count(scenes))
    print("SCENE_STARTS", starts)
    print("SCENE_LENGTHS", [round(x, 3) for x in lengths])
    print("DURATION", duration)


def check_background_gate(bg_dir, count):
    """SPEC.md §4 gate: ``bgN.png`` distinctness samples exist and every
    scene has its own moving ``clipN.mp4``. Returns the clip paths.
    ``bgN.png`` is never the on-screen background."""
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


def _clip_duration(clip):
    """Duration of a background clip in seconds, or None if unmeasurable."""
    try:
        from detour_ffmpeg import ffprobe
        from ytkit.ffmpeg_tools import probe_duration
        return probe_duration(str(clip), ffprobe())
    except Exception:
        return None


def render_scene(clip, overlay, length, out_path, *, ffmpeg=None, fps=FPS,
                 extra_vf=""):
    """Composite one scene: moving AI clip under the transparent overlay.
    ``extra_vf`` appends episode-specific filters (e.g. a color grade) to the
    background chain before the overlay.

    A clip shorter than the scene is slowed (``setpts``) to fill it — never
    looped, so the same footage cannot repeat inside one scene."""
    ffmpeg = ffmpeg or globals()["ffmpeg"]()
    grade = f",{extra_vf}" if extra_vf else ""
    clip_dur = _clip_duration(clip)
    if clip_dur is not None and length > clip_dur:
        stretch = f"setpts=PTS*{length / clip_dur:.4f},"
        input_args = ["-i", str(clip)]
    elif clip_dur is not None:
        stretch = ""
        input_args = ["-i", str(clip)]
    else:
        stretch = ""
        input_args = ["-stream_loop", "-1", "-i", str(clip)]
    cmd = [
        ffmpeg, "-y", *input_args,
        "-i", str(overlay),
        "-filter_complex",
        f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
        f"{stretch}fps={fps},trim=duration={length:.3f}{grade}[bg];[bg][1:v]overlay=0:0[v]",
        "-map", "[v]", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-r", str(fps), str(out_path),
    ]
    subprocess.run(cmd, check=True, capture_output=True)


def mux_final(video_paths, audio, out_path, *, list_path=None, ffmpeg=None,
              bgm=BGM, bgm_volume=BGM_VOLUME):
    """Concat scene videos, mix narration over BGM, loudness-normalize
    (ADR-0002). ``video_paths`` are the scene mp4s in playback order."""
    ffmpeg = ffmpeg or globals()["ffmpeg"]()
    out_path = Path(out_path)
    if list_path is None:
        list_path = out_path.with_suffix(".list.txt")
    write_concat_list([(p, None) for p in video_paths], list_path)
    cmd = [
        ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(list_path),
        "-i", str(audio), "-i", str(bgm),
        "-vf", f"scale={W}:{H},fps={FPS}",
        "-filter_complex", audio_mix_filter(bgm_volume=bgm_volume),
        "-map", "0:v:0", "-map", "[mix]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k", "-shortest", str(out_path),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    return out_path
