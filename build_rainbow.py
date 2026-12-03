"""Build the fifth Short: why rainbows appear after rain.

Rebuilt on 2026-12-03 for the held 2026-12-11 21:30 JST slot. The background
layer is six distinct moving AI-generated clips (one per scene plus a second
opening shot); bgN.png files are only samples for the distinctness gate. The
first scene cuts from rain to the bow at 1.2 s so the first visual change lands
before 2 s. The two-line keyword caption layout is unchanged.

Sources re-opened on 2026-12-03:
  Met Office  https://weather.metoffice.gov.uk/learn-about/weather/optical-effects/rainbows
  NOAA NESDIS https://www.nesdis.noaa.gov/about/k-12-education/optical-phenomena/what-causes-rainbow
Script: out_en/rainbow_script.md
"""
import json
import subprocess
import sys
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from check_backgrounds import assert_distinct_backgrounds
from background_generator import generate_backgrounds
from detour_ffmpeg import ffmpeg as _ffmpeg
FFMPEG = _ffmpeg()

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_rainbow"
W, H, FPS = 1080, 1920, 24



MODEL = ROOT / "assets" / "tts" / "kokoro" / "kokoro-v1.0.int8.onnx"
VOICES = ROOT / "assets" / "tts" / "kokoro" / "voices-v1.0.bin"
VOICE_NAME = "af_heart"
LANG = "en-us"
SPEED = 0.88

AI_PROMPTS = [
    "vertical 9:16 rain shower ending over a wet green field at dusk, water dripping from grass blades, dark clouds breaking, no rainbow yet, soft grey light, no people, no text, no watermark",
    "vertical 9:16 macro close-up of a single clear water droplet on a green leaf, sunlight entering the drop, faint prism colors along the edge, dark blurred background, no people, no text, no watermark",
    "vertical 9:16 sunlight passing through a hanging water droplet and splitting into a small color spectrum on a dark surface, macro, sharp caustic, no people, no text, no watermark",
    "vertical 9:16 close-up of light bending and reflecting inside a transparent water droplet, bright internal reflection, dark blue background, macro, no people, no text, no watermark",
    "vertical 9:16 full rainbow arc over a wet field after rain, red band on the outside and violet inside, dark storm clouds behind, low horizon, no people, no text, no watermark",
    "vertical 9:16 wide view of a rainbow rising over a calm wet meadow, soft rain still falling in the distance, dark clouds parting, no people, no text, no watermark",
]
AI_SEEDS = [20271211, 20271212, 20271213, 20271214, 20271215, 20271216]

SCENES = [
    {"narr":"A rainbow needs the Sun behind you. Yet the bow appears in front.","big":"Sun behind you","sub":"Bow in front","src":"NOAA","clips":(1, 6),"cut":1.2,"captions":["Sun behind you","Bow in front"]},
    {"narr":"This is bending, not scattering — a different trick from the sky.","big":"Bending","sub":"Not scattering","src":"NOAA","clip":2,"captions":["Bending not scattering","A different trick"]},
    {"narr":"Met Office says sunlight holds many colors. Combined, they look white to us.","big":"Many colors","sub":"White when combined","src":"Met Office","clip":3,"captions":["Many colors","White together — Met Office"]},
    {"narr":"NOAA says light bends in the drop, bounces inside, and splits into colors.","big":"Bend and bounce","sub":"Colors split in the drop","src":"NOAA","clip":4,"captions":["Bend + bounce","Colors split — NOAA"]},
    {"narr":"NOAA says red sits on top and violet below. We cannot say yet how many colors there are. We did not check the original paper. Same rain, new colors.","big":"What we cannot say","sub":"How many colors?","src":"NOAA / Met Office","clip":5,"captions":["Red top / violet below","Original paper: not checked"]},
]


def font(size, variation):
    f = ImageFont.truetype("C:/Windows/Fonts/NotoSansJP-VF.ttf", size)
    f.set_variation_by_name(variation)
    return f


def make_overlay(scene, path):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([70, 110, W - 70, 430], radius=36, fill=(2, 18, 45, 205))
    d.text((110, 150), scene["big"], font=font(76, "Bold"), fill=(255, 255, 255, 255))
    d.text((110, 270), scene["sub"], font=font(42, "Regular"), fill=(205, 230, 255, 255))
    d.text((110, 350), scene["src"], font=font(32, "Regular"), fill=(160, 200, 240, 255))
    d.rectangle([0, 1400, W, 1660], fill=(0, 10, 30, 215))
    y = 1440
    for line in scene["captions"][:2]:
        box = d.textbbox((0, 0), line, font=font(58, "Medium"))
        x = (W - (box[2] - box[0])) / 2 - box[0]
        d.text((x, y), line, font=font(58, "Medium"), fill=(255, 255, 255, 255))
        y += 72
    d.text((70, 1875), "THE DETOUR LAB", font=font(32, "Regular"), fill=(255, 255, 255, 255))
    img.save(path)


def ensure_scene_clips(count=6):
    """Each scene needs a moving clip; bgN.png are only gate samples."""
    for i in range(1, count + 1):
        clip = AI_BG / f"clip{i}.mp4"
        if not clip.is_file():
            raise FileNotFoundError(
                f"missing moving AI background clip: {clip}. Run --generate-bg first; "
                "a still frame cannot be a background (SPEC.md §4)."
            )


def render_clip(clip_idx, length, overlay, scene_out):
    """Composite one moving clip under the transparent text overlay."""
    clip = AI_BG / f"clip{clip_idx}.mp4"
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


def render_two_shot(first_idx, second_idx, cut, length, overlay, scene_out):
    """Cut from one moving clip to another inside the first scene."""
    first = AI_BG / f"clip{first_idx}.mp4"
    second = AI_BG / f"clip{second_idx}.mp4"
    second_length = max(0.1, length - cut)
    cmd = [
        FFMPEG, "-y", "-stream_loop", "-1", "-i", str(first),
        "-stream_loop", "-1", "-i", str(second), "-i", str(overlay),
        "-filter_complex",
        f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
        f"fps={FPS},trim=duration={cut:.3f},setpts=PTS-STARTPTS[a];"
        f"[1:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
        f"fps={FPS},trim=duration={second_length:.3f},setpts=PTS-STARTPTS[b];"
        f"[a][b]concat=n=2:v=1:a=0[bg];[bg][2:v]overlay=0:0[v]",
        "-map", "[v]", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-r", str(FPS), str(scene_out),
    ]
    subprocess.run(cmd, check=True, capture_output=True)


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
        wav = OUT / f"rainbow_scene{i}.wav"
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
    audio = OUT / "rainbow_narration.wav"
    with wave.open(str(audio), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(frames))
    with wave.open(str(audio), "rb") as wf:
        duration = wf.getnframes() / wf.getframerate()
    (OUT / "rainbow_scene_starts.json").write_text(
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
    ends = [starts[i + 1] - 0.1 for i in range(4)] + [duration - 0.1]
    lines = []
    for i, scene in enumerate(SCENES):
        lines += [str(i + 1), f"{stamp(starts[i])} --> {stamp(ends[i])}", scene["narr"], ""]
    (OUT / "rainbow.srt").write_text("\n".join(lines), encoding="utf8")


def generate_background():
    """Generate six distinct moving AI clips and their gate sample frames."""
    entries = generate_backgrounds(AI_PROMPTS, AI_SEEDS, AI_BG, FFMPEG)
    print("BACKGROUND_CLIPS", [str(AI_BG / f"clip{i}.mp4") for i in range(1, 7)])
    print("GENERATION_RECORD", str(AI_BG / "generation_record.json"))
    return entries


def build():
    assert_distinct_backgrounds([AI_BG / f"bg{i}.png" for i in range(1, 7)])
    ensure_scene_clips(6)
    audio, starts, duration = make_audio()
    make_srt(starts, duration)
    ends = list(starts[1:]) + [duration]
    clips = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"rainbow_overlay{i + 1}.png"
        make_overlay(scene, overlay)
        out_clip = OUT / f"rainbow_scene{i + 1}.mp4"
        dur = ends[i] - starts[i]
        if "clips" in scene:
            render_two_shot(scene["clips"][0], scene["clips"][1], scene["cut"],
                            dur, overlay, out_clip)
        else:
            render_clip(scene["clip"], dur, overlay, out_clip)
        clips.append(f"file '{out_clip}'")
    (OUT / "rainbow_list.txt").write_text("\n".join(clips), encoding="utf8")
    bgm = ROOT / "assets" / "bgm_maou" / "maou_bgm_piano12.mp3"
    final = OUT / "rainbow_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "rainbow_list.txt"),
        "-i", str(audio), "-i", str(bgm),
        "-filter_complex",
        "[1:a]volume=1.0[narr];[2:a]volume=0.10[bg];[narr][bg]amix=inputs=2:duration=first:dropout_transition=0,loudnorm=I=-14:TP=-1.5:LRA=11[mix]",
        "-map", "0:v:0", "-map", "[mix]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(final),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    print("VIDEO", final)


if __name__ == "__main__":
    if "--generate-bg" in sys.argv:
        generate_background()
    else:
        build()


