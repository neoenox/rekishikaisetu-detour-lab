"""Build the Short: a straw looks bent in water, but is not bent.

Narration: local Kokoro-82M `af_heart`, synthesized per scene (no cloud TTS).
Visuals: purpose-drawn Pillow diagram frames made for this video. No FreeVideo,
no AI-generated imagery, no real footage and no photo are reused. Music:
魔王魂 "Piano 12" at 0.06 volume; the music is not synthetic.

Sources opened and read directly with `read` on 2026-11-28:
  Oregon State University, Learning Introductory Physics with Activities,
      "Section 11.5 Refraction" — https://lipa.physics.oregonstate.edu/sec_refraction.html
  OpenStax, University Physics Volume 3, "1.3 Refraction"
      https://openstax.org/books/university-physics-volume-3/pages/1-3-refraction
  The Exploratorium, "Disappearing Glass Rods" (Science Snack)
      https://www.exploratorium.edu/snacks/disappearing-glass-rods
We did not check the original paper. Script: out_en/straw_script.md
The Exploratorium page is a museum activity about glass in oil; it is used only
for general boundary behavior (part reflected, part refracted), not for a
straw-specific measurement. Two more pages returned 404 and were not used:
https://www.exploratorium.edu/snacks/bent-stick
https://openstax.org/books/university-physics-volume-3/pages/1-4-refraction
Review fix (2026-11-28): the apparent underwater straw is drawn raised and
laterally offset, never deeper; the solid ray kinks at the water-air surface
and the dashed line is only the apparent-path guide. Narration is unchanged;
existing scene WAVs are reused so all timings stay byte-for-byte identical.
"""
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

import shorts_pipeline as sp
FFMPEG = sp.ffmpeg()

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
W, H, FPS = 1080, 1920, 24

SPEED = 0.88

SCENES = [
    {"narr": "The straw looks bent but is not bent.",
     "big": "Straw looks bent", "sub": "But is not bent", "src": "Common belief",
     "kind": "straw", "captions": ["Straw looks bent", "But it is not bent"]},
    {"narr": "Oregon State University and OpenStax point to refraction at the water-air surface.",
     "big": "Look at refraction", "sub": "Water-air surface",
     "src": "Source: Oregon State / OpenStax",
     "kind": "direction", "captions": ["Refraction", "Oregon State / OpenStax"]},
    {"narr": "Oregon State University says light changes speed between substances. That bends the ray from the straw.",
     "big": "Speed changes", "sub": "Ray bends — Oregon State",
     "src": "Source: Oregon State University", "kind": "speed",
     "captions": ["Speed changes", "Ray bends — Oregon State"]},
    {"narr": "OpenStax says light leaving water changes direction. Its fish-tank example shows one fish in two places.",
     "big": "Light changes path", "sub": "Two places — OpenStax",
     "src": "Source: OpenStax", "kind": "turn",
     "captions": ["Light turns", "Appears in two places — OpenStax"]},
    {"narr": "The Exploratorium says some light reflects at a boundary. The rest refracts.",
     "big": "Some reflected", "sub": "Rest refracts — Exploratorium",
     "src": "Source: The Exploratorium", "kind": "boundary",
     "captions": ["Some reflected", "Rest refracts — Exploratorium"]},
    {"narr": "We can say light bends at the surface. The exact shift is not in our checked sources. The straw looks bent but is not bent.",
     "big": "What we cannot say", "sub": "Original paper: not checked",
     "src": "Source: Oregon State / OpenStax / Exploratorium", "kind": "summary",
     "captions": ["Can say: light bends", "Shift: not in sources"]},
]

FINAL_CARD = {
    "big": "Straw looks bent", "sub": "But is not bent",
    "src": "Source: Oregon State / OpenStax / Exploratorium",
    "kind": "final", "captions": ["Straw looks bent", "But it is not bent"],
}


def bg_gradient(top, bottom):
    img = Image.new("RGB", (W, H), top)
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(top[k] * (1 - t) + bottom[k] * t) for k in range(3))
        d.line([(0, y), (W, y)], fill=c)
    return img


def dashed(d, p1, p2, color, width=5, step=26):
    length = math.dist(p1, p2)
    if length == 0:
        return
    ux, uy = (p2[0] - p1[0]) / length, (p2[1] - p1[1]) / length
    t = 0.0
    while t < length:
        a = (p1[0] + ux * t, p1[1] + uy * t)
        b = (p1[0] + ux * min(t + step * 0.55, length),
             p1[1] + uy * min(t + step * 0.55, length))
        d.line([a, b], fill=color, width=width)
        t += step


def glass_outline(d, top=700, bottom=1300):
    d.rounded_rectangle([150, top, 930, bottom], radius=26,
                        fill=(70, 165, 215, 55), outline=(225, 248, 255, 230), width=7)
    d.line([(155, top), (925, top)], fill=(190, 235, 255, 220), width=6)


def draw_straw(d):
    """Straight straw: the underwater part appears raised, not deeper."""
    glass_outline(d)
    d.line([(490, 480), (490, 1230)], fill=(255, 255, 255, 245), width=22)
    d.line([(490, 700), (490, 1230)], fill=(255, 242, 190, 235), width=22)
    dashed(d, (490, 700), (650, 1040), (255, 232, 150, 235), width=9)
    d.ellipse([(470, 460), (510, 500)], fill=(255, 255, 255, 245))
    sp.fit_text(d, "straight", 540, 540, 34, "Regular", (255, 245, 210, 245), 280)
    sp.fit_text(d, "looks raised", 640, 1070, 32, "Regular", (255, 232, 150, 245), 300)




def draw_direction(d):
    """Solid ray kinks at the surface; dashed line is the apparent-path guide."""
    glass_outline(d, top=730)
    d.line([(340, 500), (340, 1120)], fill=(255, 255, 255, 235), width=20)
    sp.arrow(d, (340, 1120), (610, 730), (255, 240, 170, 240), width=8)
    sp.arrow(d, (610, 730), (940, 600), (255, 240, 170, 240), width=8)
    dashed(d, (610, 730), (340, 836), (190, 230, 255, 225), width=6)
    d.ellipse([(920, 570), (980, 630)], outline=(235, 250, 255, 245), width=6)
    d.ellipse([(942, 592), (958, 608)], fill=(235, 250, 255, 245))
    sp.fit_text(d, "kink", 690, 600, 30, "Regular", (255, 240, 190, 245), 160)
    sp.fit_text(d, "apparent path", 110, 790, 30, "Regular", (190, 230, 255, 245), 280)
    sp.fit_text(d, "surface", 680, 760, 32, "Regular", (220, 245, 255, 245), 220)
    d.rounded_rectangle([110, 1320, 500, 1375], radius=16, fill=(6, 32, 70, 210))
    d.rounded_rectangle([580, 1320, 970, 1375], radius=16, fill=(6, 32, 70, 210))
    sp.fit_text(d, "Oregon State", 135, 1327, 32, "Medium", (235, 248, 255, 245), 340)
    sp.fit_text(d, "OpenStax", 740, 1327, 32, "Medium", (235, 248, 255, 245), 210)




def draw_speed(d):
    """A kinked ray crossing from water into air at a speed change."""
    d.rectangle([110, 640, 970, 940], fill=(12, 80, 140, 130))
    d.rectangle([110, 940, 970, 1240], fill=(30, 150, 205, 130))
    d.line([(110, 940), (970, 940)], fill=(235, 250, 255, 235), width=7)
    sp.arrow(d, (260, 1160), (530, 940), (255, 240, 170, 245), width=9)
    sp.arrow(d, (530, 940), (900, 760), (255, 240, 170, 245), width=9)
    dashed(d, (530, 940), (800, 720), (185, 225, 255, 200), width=5)
    sp.fit_text(d, "air", 130, 660, 36, "Bold", (225, 245, 255, 245), 160)
    sp.fit_text(d, "water", 130, 1170, 36, "Bold", (225, 245, 255, 245), 220)
    sp.fit_text(d, "speed changes", 570, 1020, 34, "Regular", (255, 240, 190, 245), 360)




def draw_turn(d):
    """OpenStax fish-tank geometry: the back-traced ray gives a shallower image."""
    d.rectangle([110, 830, 970, 1290], fill=(22, 105, 165, 140))
    d.line([(110, 830), (970, 830)], fill=(235, 250, 255, 235), width=7)
    d.ellipse([(225, 1135), (275, 1185)], fill=(255, 255, 255, 245))
    sp.arrow(d, (250, 1160), (560, 830), (255, 238, 165, 245), width=9)
    sp.arrow(d, (560, 830), (930, 570), (255, 238, 165, 245), width=9)
    dashed(d, (560, 830), (250, 1048), (190, 230, 255, 220), width=6)
    d.ellipse([(225, 1023), (275, 1073)], outline=(190, 230, 255, 235), width=6)
    d.ellipse([(900, 540), (960, 600)], outline=(235, 250, 255, 245), width=6)
    sp.fit_text(d, "real", 120, 1200, 32, "Regular", (255, 255, 255, 245), 160)
    sp.fit_text(d, "shallower", 120, 940, 30, "Regular", (190, 230, 255, 245), 240)
    sp.fit_text(d, "one object", 120, 1310, 32, "Regular", (225, 245, 255, 245), 260)
    sp.fit_text(d, "two places", 700, 1310, 32, "Regular", (225, 245, 255, 245), 260)




def draw_boundary(d):
    """At a boundary part of the light reflects; the rest refracts."""
    d.line([(540, 560), (540, 1300)], fill=(235, 250, 255, 235), width=9)
    sp.arrow(d, (120, 860), (530, 860), (255, 255, 255, 240), width=9)
    sp.arrow(d, (530, 860), (170, 640), (255, 228, 150, 240), width=8)
    sp.arrow(d, (550, 860), (950, 1060), (170, 230, 255, 240), width=8)
    sp.fit_text(d, "incoming", 120, 900, 32, "Regular", (235, 250, 255, 245), 250)
    sp.fit_text(d, "reflected", 170, 580, 32, "Regular", (255, 232, 160, 245), 260)
    sp.fit_text(d, "refracted", 710, 1080, 32, "Regular", (190, 230, 255, 245), 260)


def draw_summary(d):
    """Can say / not in sources split with a source-document icon."""
    d.rounded_rectangle([110, 590, 510, 1220], radius=28,
                        fill=(8, 50, 100, 220), outline=(180, 230, 255, 235), width=5)
    d.rounded_rectangle([570, 590, 970, 1220], radius=28,
                        fill=(12, 32, 70, 220), outline=(150, 190, 230, 220), width=5)
    sp.fit_text(d, "Can say", 150, 640, 42, "Bold", (255, 255, 255, 255), 320)
    sp.fit_text(d, "Not in sources", 610, 640, 42, "Bold", (215, 235, 255, 255), 340)
    sp.fit_text(d, "light bends", 150, 760, 38, "Medium", (255, 240, 190, 255), 320)
    sp.fit_text(d, "exact shift", 610, 760, 38, "Medium", (200, 225, 250, 255), 320)
    d.rounded_rectangle([650, 900, 890, 1120], radius=14,
                        fill=(225, 240, 255, 45), outline=(185, 215, 245, 225), width=5)
    for y in (950, 995, 1040):
        d.line([(690, y), (850, y)], fill=(185, 215, 245, 215), width=6)
    sp.fit_text(d, "not checked", 665, 1130, 30, "Regular", (190, 220, 250, 245), 240)


def draw_final(d):
    """Closing card: the corrected shallower apparent straw, no new claim."""
    glass_outline(d, top=760, bottom=1320)
    d.line([(500, 540), (500, 1260)], fill=(255, 255, 255, 245), width=22)
    d.line([(500, 760), (500, 1260)], fill=(255, 242, 190, 235), width=22)
    dashed(d, (500, 760), (640, 1040), (255, 232, 150, 235), width=9)
    sp.fit_text(d, "looks raised", 660, 870, 34, "Regular", (255, 240, 190, 245), 280)




def draw_scene_image(scene, path):
    palettes = {
        "straw": ((150, 205, 235), (6, 30, 70)),
        "direction": ((18, 75, 125), (4, 22, 58)),
        "speed": ((16, 70, 120), (4, 24, 62)),
        "turn": ((130, 195, 230), (6, 32, 72)),
        "boundary": ((18, 70, 120), (4, 26, 66)),
        "summary": ((105, 180, 225), (8, 35, 80)),
        "final": ((150, 205, 235), (6, 30, 70)),
    }
    top, bottom = palettes[scene["kind"]]
    img = bg_gradient(top, bottom)
    d = ImageDraw.Draw(img, "RGBA")
    {"straw": draw_straw, "direction": draw_direction, "speed": draw_speed,
     "turn": draw_turn, "boundary": draw_boundary, "summary": draw_summary,
     "final": draw_final}[scene["kind"]](d)
    sp.draw_chrome(d, scene["big"], scene["sub"], scene["src"],
                   scene["captions"])
    img.save(path)


def build():
    audio, starts, duration = sp.make_audio(SCENES, "straw", speed=SPEED)
    sp.make_srt(SCENES, starts, duration, OUT / "straw.srt")
    ends = list(starts[1:]) + [duration]
    sp.check_scene_lengths(starts, duration)
    final_card_at = starts[-1] + min(4.5, (ends[-1] - starts[-1]) * 0.5)
    assert starts[-1] < final_card_at < duration
    final_card = OUT / "straw_overlay_final.png"
    draw_scene_image(FINAL_CARD, final_card)
    entries = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"straw_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        if i + 1 < len(SCENES):
            entries.append((img, ends[i] - starts[i]))
        else:
            entries += [(img, final_card_at - starts[i]),
                        (final_card, ends[i] - final_card_at),
                        (final_card, None)]
    sp.write_concat_list(entries, OUT / "straw_list.txt")

    final = OUT / "straw_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "straw_list.txt"),
        "-i", str(audio), "-i", str(sp.BGM),
        "-vf", f"scale={sp.W}:{sp.H},fps={sp.FPS}",
        "-filter_complex", sp.audio_mix_filter(),
        "-map", "0:v:0", "-map", "[mix]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(sp.FPS),
        "-c:a", "aac", "-b:a", "192k", "-shortest", str(final),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    print("VIDEO", final)
    print("AUDIO", audio)
    sp.report_audio(SCENES, starts, duration,
                    sp.scene_lengths(starts, duration))
    print("FINAL_CARD_AT", final_card_at)
    sp.check_duration(duration)


if __name__ == "__main__":
    build()
