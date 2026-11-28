"""Build the Short: what really happens inside a storm cloud.

Narration: local Kokoro-82M `af_heart`. Visuals: purpose-drawn Pillow diagrams.
No FreeVideo clip, AI-generated image, real footage or photo is used. Music:
魔王魂 "Piano 12" at 0.06 volume.

Sources opened directly on 2026-11-28:
  UCAR Center for Science Education, Thunderstorms
      https://scied.ucar.edu/learning-zone/storms/thunderstorms
  NOAA / NWS JetStream, Updrafts in Action
      https://www.noaa.gov/jetstream/ll-updrafts
  NOAA / NWS JetStream, How much water is in that cloud?
      https://www.noaa.gov/jetstream/ll-h2ocontent
Script: out_en/storm_cloud_script.md
This cut is the single 25-28 s length test allowed by ASK_STUDIO_STRATEGY.md.
"""
import json
import subprocess
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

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


def ai_background(idx):
    path = AI_BG / f"bg{idx}.png"
    if not path.exists():
        raise FileNotFoundError(f"missing AI background frame: {path}")
    img = Image.open(path).convert("RGBA").resize((W, H), Image.LANCZOS)
    shade = Image.new("RGBA", (W, H), (3, 18, 44, 60))
    return Image.alpha_composite(img, shade)


def draw_scene_image(scene, path):
    idx = {"calm": 1, "cell": 2, "speed": 3, "hold": 4,
           "summary": 5, "final": 6}[scene["kind"]]
    img = ai_background(idx)
    d = ImageDraw.Draw(img, "RGBA")

    fit_text(d, scene["big"], 110, 150, 76, "Bold", (255, 255, 255, 255), 880, stroke=3)
    fit_text(d, scene["sub"], 110, 270, 42, "Regular", (205, 230, 255, 255), 880, stroke=3)
    fit_text(d, scene["src"], 110, 350, 32, "Regular", (160, 200, 240, 255), 880, stroke=3)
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


def build():
    audio, starts, duration = make_audio()
    make_srt(starts, duration)
    ends = list(starts[1:]) + [duration]
    final_at = starts[4] + 1.8
    assert starts[4] < final_at < duration
    final_card = OUT / "storm_cloud_overlay6.png"
    draw_scene_image(FINAL_CARD, final_card)
    lines = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"storm_cloud_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        if i + 1 < len(SCENES):
            lines += [f"file '{img}'", f"duration {ends[i] - starts[i]:.3f}"]
        else:
            lines += [f"file '{img}'", f"duration {final_at - starts[i]:.3f}",
                      f"file '{final_card}'", f"duration {ends[i] - final_at:.3f}"]
    lines.append(f"file '{final_card}'")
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
    build()
