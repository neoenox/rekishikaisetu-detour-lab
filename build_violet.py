"""Build the sixth Short: why the sky looks blue, not violet.

Reuses the Kokoro af_heart narration path, the FreeVideo background clips and
the two-line keyword caption layout from build_fv.py.

Sources opened and read on 2026-11-26:
  NASA Space Place       https://spaceplace.nasa.gov/blue-sky/en/
  JMA FAQ                https://www.jma.go.jp/jma/kishou/know/faq/faq13.html
  Hong Kong Observatory  https://www.hko.gov.hk/en/education/earth-science/optical-phenomena/00364-why-is-the-sky-blue.html
Script: out_en/violet_script.md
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
FVF = ROOT / "assets" / "ocean2500" / "sky"
W, H, FPS = 1080, 1920, 24



MODEL = ROOT / "assets" / "tts" / "kokoro" / "kokoro-v1.0.int8.onnx"
VOICES = ROOT / "assets" / "tts" / "kokoro" / "voices-v1.0.bin"
VOICE_NAME = "af_heart"
LANG = "en-us"
SPEED = 0.88

SCENES = [
    {"narr":"Violet is in sunlight. The sky should look violet, but it looks blue.","big":"Violet in sunlight","sub":"Sky looks blue","src":"NASA","clip":1,"captions":["Violet in sunlight","Sky looks blue"]},
    {"narr":"The answer sits in the air above us and in our eyes.","big":"Air + eyes","sub":"Two reasons","src":"JMA / HKO","clip":1,"captions":["Air + eyes","Two reasons"]},
    {"narr":"NASA says sunlight looks white but holds all the colors.","big":"White sunlight","sub":"All colors — NASA","src":"NASA","clip":1,"captions":["White sunlight","All colors — NASA"]},
    {"narr":"The Japan Meteorological Agency says violet scatters high up, so little reaches us.","big":"Violet high up","sub":"Little reaches us — JMA","src":"JMA","clip":1,"captions":["Violet high up","Little reaches us — JMA"]},
    {"narr":"Hong Kong Observatory says our eyes are less sensitive to violet than blue. We cannot say yet how much each part adds. We did not check the original paper. Violet in, blue out.","big":"Eyes favor blue","sub":"Original paper: not checked","src":"HKO","clip":1,"captions":["Eyes favor blue","Original paper: not checked"]},
]

# Scene 5's narration has natural silent gaps at +4.68 s and +10.64 s from its
# start (measured in violet_scene5.wav). Both the heading card and the caption
# strip switch at these cuts; the narration audio is generated exactly as before.
CAPTION_CUTS = {
    5: [
        (4.68, {"big": "Each part's share", "sub": "Still unknown",
                "src": "HKO", "captions": ["Each part's share", "Still unknown"]}),
        (10.64, {"big": "Violet in", "sub": "Blue out",
                 "src": "HKO", "captions": ["Violet in", "Blue out"]}),
    ],
}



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


def synth_scene(text, wav_path):
    import soundfile as sf
    from kokoro_onnx import Kokoro
    samples, sr = Kokoro(str(MODEL), str(VOICES)).create(
        text, voice=VOICE_NAME, lang=LANG, speed=SPEED
    )
    sf.write(str(wav_path), samples, sr, subtype="PCM_16")



def load_existing_audio():
    """Reuse the shipped narration so rebuilds never change the spoken audio."""
    audio = OUT / "violet_narration.wav"
    meta_path = OUT / "violet_scene_starts.json"
    if not (audio.exists() and meta_path.exists()):
        return None
    meta = json.loads(meta_path.read_text(encoding="utf8"))
    with wave.open(str(audio), "rb") as wf:
        duration = wf.getnframes() / wf.getframerate()
    if abs(duration - meta["audio_duration"]) > 0.01:
        return None
    return audio, meta["scene_starts"], duration

def make_audio():
    wavs = []
    for i, scene in enumerate(SCENES, 1):
        wav = OUT / f"violet_scene{i}.wav"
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
    audio = OUT / "violet_narration.wav"
    with wave.open(str(audio), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(frames))
    with wave.open(str(audio), "rb") as wf:
        duration = wf.getnframes() / wf.getframerate()
    (OUT / "violet_scene_starts.json").write_text(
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
    (OUT / "violet.srt").write_text("\n".join(lines), encoding="utf8")


def build():
    audio, starts, duration = load_existing_audio() or make_audio()
    make_srt(starts, duration)
    clips = []
    for i, scene in enumerate(SCENES):
        scene_end = starts[i + 1] if i + 1 < len(starts) else duration
        parts = [(starts[i], scene_end, scene)]
        for offset, change in CAPTION_CUTS.get(i + 1, ()):
            part_start, part_end, part_scene = parts[-1]
            cut = starts[i] + offset
            variant = dict(part_scene)
            variant.update(change)
            parts[-1] = (part_start, cut, part_scene)
            parts.append((cut, part_end, variant))
        for part_no, (part_start, part_end, part_scene) in enumerate(parts):
            suffix = "" if part_no == 0 else chr(ord("b") + part_no - 1)
            overlay = OUT / f"violet_overlay{i + 1}{suffix}.png"
            out_clip = OUT / f"violet_scene{i + 1}{suffix}.mp4"
            make_overlay(part_scene, overlay)
            clip = FVF / f"clip{part_scene['clip']}.mp4"
            dur = part_end - part_start
            cmd = [
                FFMPEG, "-y", "-stream_loop", "-1", "-i", str(clip),
                "-i", str(overlay),
                "-filter_complex",
                f"[0:v]scale={W}:{H},fps={FPS},trim=duration={dur:.3f}[bg];[bg][1:v]overlay=0:0[v]",
                "-map", "[v]", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS),
                str(out_clip),
            ]
            subprocess.run(cmd, check=True, capture_output=True)
            clips.append(f"file '{out_clip}'")
    (OUT / "violet_list.txt").write_text("\n".join(clips), encoding="utf8")
    bgm = ROOT / "assets" / "bgm_maou" / "maou_bgm_piano12.mp3"
    final = OUT / "violet_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "violet_list.txt"),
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




