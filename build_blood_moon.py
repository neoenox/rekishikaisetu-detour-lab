"""Build the Short: a total lunar eclipse turns the Moon red.

Follows the build_moon.py pattern: Kokoro af_heart narration, existing
FreeVideo Moon clips with a restrained ffmpeg red tint, Pillow keyword
overlays, ffmpeg concat, 魔王魂 BGM and a full-narration SRT.

Sources opened and read on 2026-11-27:
  ESA  https://www.esa.int/ESA_Multimedia/Images/2026/05/Lunar_eclipse
  NASA https://science.nasa.gov/solar-system/moon/what-you-need-to-know-about-the-nov-2022-lunar-eclipse/
  NASA https://science.nasa.gov/moon/eclipses/
Script: out_en/blood_moon_script.md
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
FVF = ROOT / "assets" / "ocean2500" / "moon"
W, H, FPS = 1080, 1920, 24

MODEL = ROOT / "assets" / "tts" / "kokoro" / "kokoro-v1.0.int8.onnx"
VOICES = ROOT / "assets" / "tts" / "kokoro" / "voices-v1.0.bin"
VOICE_NAME = "af_heart"
LANG = "en-us"
SPEED = 0.88

# Red colour grade on the AI-generated Moon clips so the Moon reads as eclipsed; disclosed in the description.
TINT = "colorchannelmixer=rr=1.0:gg=0.48:bb=0.30,eq=saturation=0.95,format=yuv420p"

SCENES = [
    {"narr":"A total lunar eclipse often lasts an hour or longer. Yet the Moon turns red, not black.","big":"Hour or longer","sub":"Red, not black","src":"Source: ESA","clip":2,"captions":["Hour or longer — ESA","Red, not black"]},
    {"narr":"The European Space Agency says Earth passes between the Sun and Moon. The Moon sits fully inside Earth's umbra.","big":"Earth in between","sub":"Moon inside the umbra","src":"Source: ESA","clip":3,"captions":["Earth between Sun and Moon","Umbra — ESA"]},
    {"narr":"NASA: the only sunlight reaching the Moon goes through Earth's atmosphere. Blue scatters; red passes through.","big":"Atmosphere filter","sub":"Blue scatters, red passes","src":"Source: NASA","clip":2,"captions":["Atmosphere filters light — NASA","Blue scatters, red passes"]},
    {"narr":"NASA says the same effect makes sunsets red. All the world's sunrises and sunsets fall on the Moon.","big":"Sunset red","sub":"All sunsets on the Moon","src":"Source: NASA","clip":3,"captions":["Sunset red — NASA","All sunsets on the Moon"]},
    {"narr":"We can say the red is filtered sunlight. How deep the red gets, we cannot say yet. Red, not black.","big":"What we cannot say","sub":"Original paper: not checked","src":"Source: NASA / ESA","clip":2,"captions":["Filtered sunlight","Shade: cannot say yet"]},
]


def font(size, variation):
    f = ImageFont.truetype("C:/Windows/Fonts/NotoSansJP-VF.ttf", size)
    f.set_variation_by_name(variation)
    return f


def make_overlay(scene, path):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([70, 110, W - 70, 430], radius=36, fill=(35, 8, 12, 205))
    d.text((110, 150), scene["big"], font=font(76, "Bold"), fill=(255, 255, 255, 255))
    d.text((110, 270), scene["sub"], font=font(42, "Regular"), fill=(255, 220, 220, 255))
    d.text((110, 350), scene["src"], font=font(32, "Regular"), fill=(245, 190, 190, 255))
    d.rectangle([0, 1480, W, 1790], fill=(28, 4, 10, 215))
    y = 1515
    for line in scene["captions"][:2]:
        box = d.textbbox((0, 0), line, font=font(58, "Medium"))
        x = (W - (box[2] - box[0])) / 2 - box[0]
        d.text((x, y), line, font=font(58, "Medium"), fill=(255, 255, 255, 255))
        y += 72
    d.text((70, 1690), "THE DETOUR LAB", font=font(32, "Regular"), fill=(255, 255, 255, 255))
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
        wav = OUT / f"blood_moon_scene{i}.wav"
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
    audio = OUT / "blood_moon_narration.wav"
    with wave.open(str(audio), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(frames))
    with wave.open(str(audio), "rb") as wf:
        duration = wf.getnframes() / wf.getframerate()
    (OUT / "blood_moon_scene_starts.json").write_text(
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
    (OUT / "blood_moon.srt").write_text("\n".join(lines), encoding="utf8")


def build():
    audio, starts, duration = make_audio()
    make_srt(starts, duration)
    ends = list(starts[1:]) + [duration]
    clips = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"blood_moon_overlay{i + 1}.png"
        make_overlay(scene, overlay)
        clip = FVF / f"clip{scene['clip']}.mp4"
        out_clip = OUT / f"blood_moon_scene{i + 1}.mp4"
        dur = ends[i] - starts[i]
        cmd = [
            FFMPEG, "-y", "-stream_loop", "-1", "-i", str(clip),
            "-i", str(overlay),
            "-filter_complex",
            f"[0:v]scale={W}:{H},fps={FPS},trim=duration={dur:.3f},{TINT}[bg];"
            f"[bg][1:v]overlay=0:0[v]",
            "-map", "[v]", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS),
            str(out_clip),
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        clips.append(f"file '{out_clip}'")
    (OUT / "blood_moon_list.txt").write_text("\n".join(clips), encoding="utf8")
    bgm = ROOT / "assets" / "bgm_maou" / "maou_bgm_piano12.mp3"
    final = OUT / "blood_moon_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "blood_moon_list.txt"),
        "-i", str(audio), "-i", str(bgm),
        "-filter_complex",
        "[1:a]volume=1.0[narr];[2:a]volume=0.10[bg];[narr][bg]amix=inputs=2:duration=first:dropout_transition=0,loudnorm=I=-14:TP=-1.5:LRA=11[mix]",
        "-map", "0:v:0", "-map", "[mix]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(final),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    print("VIDEO", final)


if __name__ == "__main__":
    build()
