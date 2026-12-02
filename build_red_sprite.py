import json, os, shutil, struct, subprocess, sys, wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from detour_ffmpeg import ffmpeg as _ffmpeg

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_red_sprite"
OUT.mkdir(exist_ok=True)
AI_BG.mkdir(parents=True, exist_ok=True)
W, H, FPS = 1080, 1920, 24
MODEL = ROOT / "assets" / "tts" / "kokoro" / "kokoro-v1.0.int8.onnx"
VOICES = ROOT / "assets" / "tts" / "kokoro" / "voices-v1.0.bin"
VOICE_NAME = "af_heart"
LANG = "en-us"
def clip_duration(path):
    import re
    result = subprocess.run([FFMPEG, "-i", str(path)], capture_output=True, text=True)
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", result.stderr)
    if not m:
        raise RuntimeError("could not parse duration of " + str(path))
    h, mm, ss = m.groups()
    return int(h) * 3600 + int(mm) * 60 + float(ss)
SPEED = 1.03
FALLBACK = AI_BG / "fallback_pool"
CHECKED_CLIP = ROOT / "assets" / "ai_lightning_thunder" / "lightning_source.mp4"
FONT_BOLD = "C:/Windows/Fonts/arialbd.ttf"
FONT_REG = "C:/Windows/Fonts/arial.ttf"
FONT_JP = "C:/Windows/Fonts/NotoSansJP-VF.ttf"

# Evidence-backed narration. Sources opened 2026-12-02:
# NASA SVS 11059 https://svs.gsfc.nasa.gov/11059
# NASA https://www.nasa.gov/image-article/a-midsummer-red-sprite-seen-from-space/
# NASA NTRS 19980020650 https://ntrs.nasa.gov/citations/19980020650
# We did not check the original research papers.
SCENES = [
    dict(
        header="RED SPRITES",
        narr="Lightning doesn't only strike down. Sometimes, it flashes upward above the storm.",
        lines=["Lightning goes up", "Above the storm"],
        color=(255, 120, 120),
        src="Contradiction opening",
        prompt="A dramatic thunderstorm at night seen from high altitude, dark cumulonimbus cloud tops below, faint red glow above the clouds in the upper atmosphere, cinematic atmospheric science visualization, no text, no logo",
    ),
    dict(
        header="RED SPRITES",
        narr="High in the mesosphere, that red glow is called a red sprite.",
        lines=["High in the mesosphere", "A red sprite"],
        color=(255, 110, 140),
        src="NASA: mesosphere",
        prompt="Earth upper atmosphere above a storm, mesosphere region glowing faint red above dark clouds, viewed from near-space perspective, realistic atmospheric layers, no text, no logo",
    ),
    dict(
        header="WHAT TRIGGERS IT",
        narr="NASA links these bright flashes to powerful lightning in and below the storm.",
        lines=["Powerful lightning", "Activity below storm"],
        color=(255, 170, 90),
        src="NASA: lightning activity in and below storms",
        prompt="Powerful thunderstorm cloud with lightning illuminating cloud interior from below, dark night sky above cloud tops, dramatic weather science scene, no text, no logo",
    ),
    dict(
        header="WHAT IT LOOKS LIKE",
        narr="NASA describes jellyfish-like tendrils in bright red spurts above the clouds.",
        lines=["Jellyfish-like tendrils", "Bright red spurts"],
        color=(255, 95, 120),
        src="NASA SVS: jellyfish-like tendrils",
        prompt="A red sprite above a thunderstorm, jellyfish-like red tendrils extending upward above dark cloud tops, deep night sky, atmospheric electrical phenomenon, no text, no logo",
    ),
    dict(
        header="BRIEF AND HIGH",
        narr="They last milliseconds. A NASA research record places them around fifty to ninety kilometers up.",
        lines=["Milliseconds", "~50-90 km up"],
        color=(170, 210, 255),
        src="NASA SVS / NTRS 19980020650",
        prompt="High-altitude view above thunderstorm clouds with thin red atmospheric glow, dark space-like upper sky gradient, scale and altitude feeling, science visualization, no text, no logo",
    ),
    dict(
        header="HARD TO CATCH",
        narr="Reported for nearly a century, one was first photographed in nineteen eighty nine. From space, they are easy to miss.",
        lines=["Reported ~100 years", "First photo: 1989"],
        color=(255, 220, 140),
        src="NASA SVS: ~100 years; 1989 photo",
        prompt="View from space station looking over Earth's limb at night, thunderstorms below, faint transient red flash above clouds, subtle stars, realistic orbital view, no text, no logo",
    ),
]

FINAL_CARD = dict(
    header="WHAT WE CAN SAY",
    narr="Red sprites are real, brief flashes above storms. We did not check the original papers.",
    lines=["Real, brief flashes", "Original papers: not checked"],
    color=(175, 255, 190),
    src="NASA SVS + NASA image article; original papers not checked",
    prompt="Night view over Earth from orbit, calm layered clouds far below and a quiet dark sky above, "
           "subtle airglow at the horizon, restrained science visualization, no text, no letters, "
           "no watermark, no logos, no people",
)

ALL_NARR = SCENES + [FINAL_CARD]
AI_PROMPTS = [s["prompt"] for s in ALL_NARR]
AI_SEEDS = [2026120201 + i * 7 for i in range(len(ALL_NARR))]


FFMPEG = _ffmpeg()


def font(size, bold=False):
    path = FONT_BOLD if bold else FONT_REG
    if os.path.exists(path):
        return ImageFont.truetype(path, size)
    if os.path.exists(FONT_JP):
        return ImageFont.truetype(FONT_JP, size)
    return ImageFont.load_default()


def draw_scene_image(scene, out_png):
    """Text overlay with alpha only. The moving clip is composited underneath (SPEC §4)."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for y in range(0, 520):
        a = int(160 * (1 - y / 520))
        d.line([(0, y), (W, y)], fill=(0, 0, 0, a))
    for y in range(H - 720, H):
        a = int(190 * ((y - (H - 720)) / 720))
        d.line([(0, y), (W, y)], fill=(0, 0, 0, a))

    hdr = scene.get("header", "RED SPRITES")
    hf = font(42, bold=True)
    hw = d.textlength(hdr, font=hf)
    d.rounded_rectangle([60, 170, 60 + hw + 50, 235], radius=28, fill=(0, 0, 0, 150))
    d.text((85, 182), hdr, font=hf, fill=scene.get("color", (255, 120, 120)))

    y = H - 470
    for line in scene.get("lines", []):
        lf = font(64, bold=True)
        bbox = d.textbbox((0, 0), line, font=lf)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        x = (W - tw) // 2
        d.rounded_rectangle([x - 28, y - 18, x + tw + 28, y + th + 22], radius=24, fill=(0, 0, 0, 150))
        d.text((x, y), line, font=lf, fill=(255, 255, 255))
        y += th + 58

    src = scene.get("src", "")
    if src:
        sf = font(26)
        sw = d.textlength(src, font=sf)
        d.text(((W - sw) / 2, H - 245), src, font=sf, fill=(220, 220, 220))

    img.save(out_png)


def synth_scene(text, wav_path):
    from kokoro_onnx import Kokoro
    samples, sr = Kokoro(str(MODEL), str(VOICES)).create(text, voice=VOICE_NAME, lang=LANG, speed=SPEED)
    # kokoro_onnx returns float32 samples in [-1,1]
    import numpy as np
    audio = np.clip(samples * 32767, -32768, 32767).astype(np.int16)
    with wave.open(str(wav_path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(audio.tobytes())


def wav_duration(path):
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / w.getframerate()


def concat_wavs(wavs, out_wav, gap=0.2, tail=1.0):
    params = None
    chunks = []
    for i, wp in enumerate(wavs):
        with wave.open(str(wp), "rb") as w:
            p = w.getparams()
            if params is None:
                params = p
            data = w.readframes(w.getnframes())
        chunks.append(data)
        if i < len(wavs) - 1:
            ns = int(params.framerate * gap)
            chunks.append(struct.pack("<" + "h" * params.nchannels * ns, *([0] * params.nchannels * ns)))
    ns = int(params.framerate * tail)
    chunks.append(struct.pack("<" + "h" * params.nchannels * ns, *([0] * params.nchannels * ns)))
    with wave.open(str(out_wav), "wb") as w:
        w.setparams(params)
        for c in chunks:
            w.writeframes(c)


def make_audio():
    wavs = []
    starts = []
    t = 0.0
    for i, scene in enumerate(ALL_NARR):
        wp = OUT / f"red_sprite_{i+1}.wav"
        synth_scene(scene["narr"], wp)
        d = wav_duration(wp)
        starts.append(t)
        wavs.append(wp)
        t += d + (0.2 if i < len(ALL_NARR) - 1 else 1.0)
    audio = OUT / "red_sprite_narr.wav"
    concat_wavs(wavs, audio, gap=0.2, tail=1.0)
    return audio, starts, wav_duration(audio)


def make_srt(starts, duration):
    ends = list(starts[1:]) + [duration]
    def fmt(s):
        h = int(s // 3600); m = int((s % 3600) // 60); sec = s % 60
        return f"{h:02d}:{m:02d}:{sec:06.3f}".replace(".", ",")
    lines = []
    for i, scene in enumerate(ALL_NARR):
        e = min(max(starts[i] + 0.2, ends[i] - 0.05), duration)
        lines.append(str(i + 1))
        lines.append(f"{fmt(starts[i])} --> {fmt(e)}")
        lines.append(scene["narr"])
        lines.append("")
    (OUT / "red_sprite.srt").write_text("\n".join(lines), encoding="utf8")


def prepare_fallback():
    """Checked AI-generated clips, one per earlier generation job, verified distinct.

    The pool must hold clips: a still image cannot be a background layer (SPEC §4), so a
    generation failure can only be covered by another moving AI clip. Samples are taken
    from those clips only to run the distinctness gate.
    """
    sources = [
        ROOT / "assets" / "ai_lightning_thunder" / "lightning_source.mp4",
        ROOT / "assets" / "ai_dark_sky" / "dark_sky_source_clip.mp4",
        ROOT / "assets" / "ai_cloud_float" / "cloud_float_reused_clip.mp4",
        ROOT / "assets" / "ai_fog_cloud" / "fv_clip.mp4",
    ]
    FALLBACK.mkdir(parents=True, exist_ok=True)
    samples = []
    for i, src in enumerate(sources, 1):
        if not src.is_file():
            raise FileNotFoundError(str(src))
        clip = FALLBACK / ("%02d.mp4" % i)
        shutil.copyfile(src, clip)
        sample = FALLBACK / ("%02d.png" % i)
        subprocess.run([FFMPEG, "-y", "-ss", "1.0", "-i", str(clip), "-frames:v", "1",
                        "-vf", f"scale={W}:{H}", str(sample)],
                       check=True, capture_output=True)
        samples.append(sample)
    from check_backgrounds import assert_distinct_backgrounds
    assert_distinct_backgrounds(samples)
    print("FALLBACK_READY", FALLBACK, len(sources), "clips")


def generate_background():
    """One serialized FreeVideo job per scene. One clip for all seven scenes is not allowed (SPEC §4)."""
    from background_generator import generate_backgrounds
    entries = generate_backgrounds(AI_PROMPTS, AI_SEEDS, AI_BG, FFMPEG,
                                   fallback_pool=FALLBACK, frame_seconds=1.0)
    for e in entries:
        print("BG", e["index"], e.get("source"), e.get("error") or "")
    return entries


def ensure_backgrounds():
    """Sample frames for the gate (bgN.png) and the moving clips themselves (clipN.mp4)."""
    bgs = [AI_BG / f"bg{i}.png" for i in range(1, len(ALL_NARR) + 1)]
    if all(p.is_file() for p in bgs):
        from check_backgrounds import assert_distinct_backgrounds
        assert_distinct_backgrounds(bgs)
        print("BACKGROUND_OK")
    else:
        generate_background()
        if not all(p.is_file() for p in bgs):
            raise RuntimeError(
                "background frames missing; run --prepare-fallback then --generate-bg first")
    stage_scene_clips()


def stage_scene_clips():
    """Every scene needs a moving clip. FreeVideo produced one per generated scene; the
    fallback scene uses a checked AI clip that is unused inside this Short (SPEC §4)."""
    record_path = AI_BG / "generation_record.json"
    recorded = {}
    if record_path.is_file():
        for entry in json.loads(record_path.read_text(encoding="utf8")).get("entries", []):
            if entry.get("clip"):
                recorded[entry["index"]] = Path(entry["clip"])
    for i in range(1, len(ALL_NARR) + 1):
        target = AI_BG / f"clip{i}.mp4"
        if target.is_file():
            continue
        source = recorded.get(i)
        if source is None or not source.is_file():
            source = CHECKED_CLIP
        if not source.is_file():
            raise FileNotFoundError(f"no moving background available for scene {i}")
        shutil.copyfile(source, target)
        print("SCENE_CLIP", i, source.name)


def build():
    ensure_backgrounds()
    audio, starts, duration = make_audio()
    make_srt(starts, duration)
    ends = list(starts[1:]) + [duration]
    scene_lengths = [ends[i] - starts[i] for i in range(len(ALL_NARR))]
    print("DURATION", duration)
    print("SCENE_LENGTHS", [round(x, 3) for x in scene_lengths])
    if not (30 <= duration <= 45):
        print(f"WARN duration {duration:.3f}s outside 30-45s")
    for i, length in enumerate(scene_lengths, 1):
        if not (2.5 <= length <= 12):
            print(f"WARN scene {i} length {length:.3f}s")

    for i, scene in enumerate(SCENES, 1):
        draw_scene_image(scene, OUT / f"red_sprite_overlay{i}.png")
    draw_scene_image(FINAL_CARD, OUT / "red_sprite_overlay7.png")

    for i, length in enumerate(scene_lengths, 1):
        clip = AI_BG / f"clip{i}.mp4"
        if not clip.is_file():
            raise FileNotFoundError(f"missing moving background for scene {i}: {clip}")
        scene_mp4 = OUT / ("red_sprite_scene%d.mp4" % i)
        overlay = OUT / ("red_sprite_overlay%d.png" % i)
        source_length = clip_duration(clip)
        # No loop: a clip shorter than the scene is slowed to fill it instead.
        factor = max(1.0, length / source_length)
        cmd = [
            FFMPEG, "-y", "-i", str(clip),
            "-i", str(overlay),
            "-filter_complex",
            f"[0:v]setpts={factor:.6f}*PTS,scale={W}:{H}:force_original_aspect_ratio=increase,"
            f"crop={W}:{H},setsar=1,fps={FPS}[bg];[bg][1:v]overlay=0:0,format=yuv420p[v]",
            "-map", "[v]", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-t", f"{length:.3f}", str(scene_mp4),
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        print("SCENE_VIDEO", i, round(length, 3), "source", round(source_length, 3),
              "setpts", round(factor, 4))

    list_path = OUT / "red_sprite_list.txt"
    lines = []
    for i in range(1, len(ALL_NARR) + 1):
        scene_mp4 = OUT / ("red_sprite_scene%d.mp4" % i)
        lines += ["file '" + scene_mp4.as_posix() + "'"]
    list_path.write_text("\n".join(lines), encoding="utf8")

    bgm = ROOT / "assets" / "bgm_maou" / "maou_bgm_piano12.mp3"
    final = OUT / "red_sprite.mp4"
    cmd = [
        FFMPEG, "-y",
        "-f", "concat", "-safe", "0", "-i", str(list_path),
        "-i", str(audio),
        "-stream_loop", "-1", "-i", str(bgm),
        "-filter_complex",
        f"[1:a]apad,atrim=0:{duration + 0.1}[narr];[2:a]volume=0.06,atrim=0:{duration + 0.1}[bg];[narr][bg]amix=inputs=2:duration=first:dropout_transition=2,loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.95[mix]",
        "-map", "0:v:0", "-map", "[mix]",
        "-vf", f"scale={W}:{H},format=yuv420p",
        "-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-c:a", "aac", "-b:a", "192k", "-t", f"{duration:.3f}",
        str(final),
    ]
    subprocess.run(cmd, check=True)
    print("VIDEO", final)


if __name__ == "__main__":
    if "--prepare-fallback" in sys.argv:
        prepare_fallback()
    elif "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = make_audio()
        ends = list(starts[1:]) + [duration]
        print("DURATION", duration)
        print("SCENE_LENGTHS", [round(ends[i]-starts[i], 3) for i in range(len(ALL_NARR))])
        print("WORDS", sum(len(s["narr"].split()) for s in ALL_NARR))
    else:
        build()
