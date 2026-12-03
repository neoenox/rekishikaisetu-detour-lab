"""Build the Short: clear glass does not mean light passes through unchanged.

Narration: local Kokoro-82M `af_heart`, synthesized per scene (no cloud TTS).
Visuals: purpose-drawn Pillow diagram frames made for this video. No FreeVideo,
no AI-generated imagery, no real footage and no photo are reused. Music:
魔王魂 "Piano 12" at 0.06 volume; the music is not synthetic.

Sources re-opened directly with `read` on 2026-11-28; both quoted passages
confirmed after direct retries (first attempts failed: Penn State ECONNRESET,
Corning HTTP 403 / bot protection). No URL remained unusable. No browser used:
  Penn State MATSE 81, "Why is Glass Transparent?"
      https://courses.ems.psu.edu/matse81/book/export/html/2154
  The Corning Museum of Glass, "Transparency & Light in Glass & Art"
      https://blog.cmog.org/2015/transparency-light-glass-art
We did not check the original paper. Script: out_en/glass_script.md
Review fix: scenes 1-4 narration WAVs are reused from the first build; only
scene 5 was re-synthesized. Scene 5 cuts to a closing card at 29.0 s.
"""
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
W, H, FPS = sp.W, sp.H, sp.FPS

FINAL_CARD_AT = 29.0
SPEED = 0.88

SCENES = [
    {"narr": "Clear glass does not mean light passes through unchanged.",
     "big": "Clear glass", "sub": "Light still changes", "src": "Common belief",
     "kind": "clear", "captions": ["Clear glass", "Light still changes"]},
    {"narr": "Penn State and the Corning Museum of Glass point to structure and electrons.",
     "big": "Structure + electrons", "sub": "Penn State / Corning", "src": "Source: both pages",
     "kind": "network", "captions": ["Structure + electrons", "Penn State / Corning"]},
    {"narr": "Penn State says glass has no states electrons can jump to by absorbing visible light.",
     "big": "No visible-light states", "sub": "Penn State", "src": "Source: Penn State",
     "kind": "levels", "captions": ["No visible-light states", "Penn State"]},
    {"narr": "The Corning Museum says visible photons lack the energy to move electrons. They pass through. The far side reflects light back.",
     "big": "Photons pass through", "sub": "Far side reflects", "src": "Source: Corning Museum",
     "kind": "farside", "captions": ["Photons pass through", "Far side reflects — Corning"]},
    {"narr": "We can say why light is not absorbed. The reflected share is not covered by our checked sources. Clear glass, light still changes.",
     "big": "What we cannot say", "sub": "Original paper: not checked", "src": "Source: Penn State / Corning",
     "kind": "summary", "captions": ["We can say: not absorbed", "Reflected share: not in sources"]},
]

FINAL_CARD = {
    "big": "Clear glass", "sub": "Light still changes", "src": "Source: Penn State / Corning",
    "kind": "final", "captions": ["Clear glass", "Light still changes"],
}


def bg_gradient(top, bottom):
    img = Image.new("RGB", (W, H), top)
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(top[k] * (1 - t) + bottom[k] * t) for k in range(3))
        d.line([(0, y), (W, y)], fill=c)
    return img


def draw_clear(d):
    """Pane with incoming light, a transmitted path and a reflected path."""
    d.rounded_rectangle([440, 560, 640, 1290], radius=18,
                        fill=(185, 230, 245, 65), outline=(230, 250, 255, 235), width=7)
    for y in (690, 810, 930, 1050):
        sp.arrow(d, (120, y), (420, y), (255, 255, 255, 235), width=8, head=22)
        sp.arrow(d, (660, y), (980, y - 24), (255, 255, 255, 225), width=8, head=22)
    sp.arrow(d, (470, 770), (170, 570), (255, 226, 150, 215), width=7, head=20)
    sp.fit_text(d, "incoming", 120, 1330, 36, "Regular", (225, 245, 255, 245), 300)
    sp.fit_text(d, "outgoing", 660, 1330, 36, "Regular", (225, 245, 255, 245), 320)
    sp.fit_text(d, "part reflected", 250, 550, 30, "Regular", (255, 232, 170, 240), 280)


def draw_network(d):
    """Amorphous network beside a widely spaced pair of energy levels."""
    nodes = [(140, 620), (230, 700), (330, 630), (430, 720), (150, 840),
             (260, 900), (370, 980), (470, 880), (180, 1090), (300, 1160),
             (430, 1150), (490, 1020)]
    links = [(0, 1), (1, 2), (2, 3), (0, 4), (4, 5), (5, 1), (5, 6),
             (6, 2), (6, 7), (7, 3), (4, 8), (8, 9), (9, 5), (9, 10),
             (10, 6), (10, 11), (11, 7), (8, 10)]
    for a, b in links:
        d.line([nodes[a], nodes[b]], fill=(120, 200, 235, 145), width=5)
    for i, (x, y) in enumerate(nodes):
        r = 16 if i % 3 else 11
        c = (240, 250, 255, 235) if i % 3 else (150, 220, 255, 235)
        d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    d.rounded_rectangle([580, 520, 990, 1300], radius=24,
                        fill=(6, 30, 70, 180), outline=(140, 200, 235, 225), width=4)
    d.line([(650, 760), (920, 760)], fill=(240, 250, 255, 240), width=9)
    d.line([(650, 1080), (920, 1080)], fill=(240, 250, 255, 240), width=9)
    d.ellipse([768, 1052, 796, 1080], fill=(255, 225, 140, 250))
    sp.fit_text(d, "amorphous", 120, 1330, 34, "Regular", (225, 245, 255, 245), 380)
    sp.fit_text(d, "levels far apart", 620, 1330, 32, "Regular", (215, 240, 255, 245), 350)


def draw_levels(d):
    """A visible photon too weak to lift an electron across the gap."""
    d.rounded_rectangle([100, 520, 980, 1300], radius=28,
                        fill=(6, 28, 68, 190), outline=(130, 195, 235, 225), width=4)
    d.line([(170, 720), (900, 720)], fill=(240, 250, 255, 245), width=9)
    d.line([(170, 1120), (900, 1120)], fill=(240, 250, 255, 245), width=9)
    d.ellipse([480, 1095, 510, 1125], fill=(255, 225, 140, 255))
    pts = [(x, 1000 + 18 * math.sin((x - 130) / 18)) for x in range(130, 440, 6)]
    d.line(pts, fill=(255, 242, 160, 240), width=7)
    sp.arrow(d, (435, 1000), (545, 1000), (255, 242, 160, 240), width=7, head=20)
    for y in range(770, 1080, 42):
        d.line([(720, y), (720, min(y + 20, 1080))], fill=(255, 150, 150, 175), width=6)
    sp.fit_text(d, "visible photon", 140, 1330, 34, "Regular", (255, 242, 175, 245), 400)
    sp.fit_text(d, "gap too wide", 660, 1330, 34, "Regular", (255, 190, 190, 245), 400)


def draw_farside(d):
    """Light through a pane, reflected from an object behind it, back to an eye."""
    d.rounded_rectangle([420, 560, 590, 1290], radius=16,
                        fill=(180, 225, 245, 70), outline=(230, 250, 255, 235), width=6)
    for y in (720, 860, 1000):
        sp.arrow(d, (110, y), (400, y), (255, 255, 255, 235), width=8, head=22)
        sp.arrow(d, (610, y), (780, y), (255, 255, 255, 225), width=8, head=22)
    d.ellipse([790, 700, 960, 1080], fill=(255, 170, 120, 230),
              outline=(255, 235, 210, 245), width=6)
    sp.arrow(d, (790, 920), (640, 1180), (255, 205, 140, 235), width=8, head=22)
    sp.arrow(d, (400, 1180), (235, 1180), (255, 205, 140, 235), width=8, head=22)
    d.ellipse([80, 1120, 220, 1240], outline=(240, 250, 255, 240), width=6)
    d.ellipse([140, 1150, 180, 1210], fill=(90, 170, 220, 245))
    sp.fit_text(d, "glass", 440, 1330, 32, "Regular", (225, 245, 255, 245), 160)
    sp.fit_text(d, "object", 790, 1100, 32, "Regular", (255, 235, 210, 245), 190)
    sp.fit_text(d, "eye", 120, 1060, 32, "Regular", (225, 245, 255, 245), 120)


def draw_summary(d):
    """One thing we can say; the other is outside our checked sources."""
    d.rounded_rectangle([90, 520, 530, 1300], radius=24,
                        fill=(8, 32, 72, 245), outline=(130, 195, 235, 225), width=4)
    d.rounded_rectangle([550, 520, 990, 1300], radius=24,
                        fill=(120, 190, 235, 235), outline=(225, 245, 255, 225), width=4)
    sp.arrow(d, (150, 820), (450, 820), (255, 242, 160, 240), width=9, head=22)
    d.rounded_rectangle([265, 700, 295, 940], radius=8,
                        fill=(190, 235, 250, 105), outline=(230, 250, 255, 230), width=5)
    d.rounded_rectangle([640, 700, 900, 1020], radius=14,
                        fill=(235, 248, 255, 210), outline=(20, 70, 110, 235), width=6)
    for y in (780, 850, 920):
        d.line([(675, y), (865, y)], fill=(35, 95, 140, 210), width=6)
    sp.fit_text(d, "not absorbed", 130, 1330, 34, "Regular", (225, 245, 255, 245), 390)
    sp.fit_text(d, "not in sources", 630, 1060, 32, "Regular", (20, 70, 110, 245), 340)
    sp.fit_text(d, "not covered", 620, 1330, 34, "Regular", (215, 240, 255, 245), 370)


def draw_final(d):
    """Closing card: the opening idea returns without any new claim."""
    d.rounded_rectangle([430, 620, 650, 1180], radius=18,
                        fill=(185, 230, 245, 65), outline=(230, 250, 255, 235), width=7)
    sp.arrow(d, (130, 900), (410, 900), (255, 255, 255, 235), width=10, head=26)
    sp.arrow(d, (670, 900), (970, 860), (255, 255, 255, 225), width=10, head=26)
    sp.arrow(d, (470, 860), (170, 650), (255, 226, 150, 215), width=8, head=22)
    sp.fit_text(d, "incoming", 130, 1240, 36, "Regular", (225, 245, 255, 245), 300)
    sp.fit_text(d, "outgoing", 680, 1240, 36, "Regular", (225, 245, 255, 245), 320)
    sp.fit_text(d, "part reflected", 230, 570, 30, "Regular", (255, 232, 170, 240), 280)


def draw_scene_image(scene, path):
    palettes = {
        "clear": ((150, 205, 235), (6, 30, 70)),
        "network": ((18, 75, 125), (4, 22, 58)),
        "levels": ((16, 70, 120), (4, 24, 62)),
        "farside": ((130, 195, 230), (6, 32, 72)),
        "summary": ((105, 180, 225), (8, 35, 80)),
        "final": ((150, 205, 235), (6, 30, 70)),
    }
    top, bottom = palettes[scene["kind"]]
    img = bg_gradient(top, bottom)
    d = ImageDraw.Draw(img, "RGBA")
    {"clear": draw_clear, "network": draw_network, "levels": draw_levels,
     "farside": draw_farside, "summary": draw_summary, "final": draw_final}[scene["kind"]](d)

    sp.draw_chrome(d, scene["big"], scene["sub"], scene["src"],
                   scene["captions"])
    img.save(path)


def build():
    # Scenes 1-4 reuse reviewed narration WAVs; only scene 5 is re-synthesized.
    wavs = []
    for i in range(1, len(SCENES)):
        wav = OUT / f"glass_scene{i}.wav"
        if not wav.exists():
            raise FileNotFoundError(f"Reused narration missing: {wav}")
        wavs.append(wav)
    last_wav = OUT / f"glass_scene{len(SCENES)}.wav"
    sp.synth_scene(SCENES[-1]["narr"], last_wav, speed=SPEED)
    wavs.append(last_wav)
    audio, starts, duration = sp.assemble_audio(wavs, "glass", preserve=True)
    sp.make_srt(SCENES, starts, duration, OUT / "glass.srt")
    ends = list(starts[1:]) + [duration]
    sp.check_scene_lengths(starts, duration)
    assert starts[-1] < FINAL_CARD_AT < duration
    final_card = OUT / "glass_overlay5b.png"
    draw_scene_image(FINAL_CARD, final_card)
    entries = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"glass_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        if i + 1 < len(SCENES):
            entries.append((img, ends[i] - starts[i]))
        else:
            entries += [(img, FINAL_CARD_AT - starts[i]),
                        (final_card, ends[i] - FINAL_CARD_AT),
                        (final_card, None)]
    sp.write_concat_list(entries, OUT / "glass_list.txt")

    final = OUT / "glass_fv.mp4"
    cmd = [
        sp.ffmpeg(), "-y", "-f", "concat", "-safe", "0",
        "-i", str(OUT / "glass_list.txt"),
        "-i", str(audio), "-i", str(sp.BGM),
        "-vf", f"scale={W}:{H},fps={FPS}",
        "-filter_complex", sp.audio_mix_filter(),
        "-map", "0:v:0", "-map", "[mix]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k", "-shortest", str(final),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    print("VIDEO", final)
    print("AUDIO", audio)
    print("SCENE_STARTS", starts)
    print("DURATION", duration)
    sp.report_audio(SCENES, starts, duration,
                    sp.scene_lengths(starts, duration))
    print("FINAL_CARD_AT", FINAL_CARD_AT)
    sp.check_duration(duration)


if __name__ == "__main__":
    build()
