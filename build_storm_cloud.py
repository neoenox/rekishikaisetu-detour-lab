"""Build the Short: what really happens inside a storm cloud.

Narration: local Kokoro-82M `af_heart` via ``short_build`` (the standard
pipeline — see IMPLEMENTATION_MAP.md). The background layer must be moving
AI-generated video: one distinct `clipN.mp4` per scene. The `bgN.png` files
are only sample frames for the distinctness gate, never the on-screen
background. Text and small arrows are transparent overlays, not the
background. Music: 魔王魂 "Piano 12" at 0.06 volume.

Sources opened directly on 2026-11-28:
  UCAR Center for Science Education, Thunderstorms
      https://scied.ucar.edu/learning-zone/storms/thunderstorms
  NOAA / NWS JetStream, Updrafts in Action
      https://www.noaa.gov/jetstream/ll-updrafts
  NOAA / NWS JetStream, How much water is in that cloud?
      https://www.noaa.gov/jetstream/ll-h2ocontent
Script: out_en/storm_cloud_script.md
This cut is the single 25-28 s length test allowed by ASK_STUDIO_STRATEGY.md.
Replacement slot: 2027-03-01 21:30 JST (held pending the background rebuild). This build does not upload or schedule.

Optional commands (run in this order):
  PYTHONPATH=E:\\yt-shorts-kit python build_storm_cloud.py --generate-bg
  PYTHONPATH=E:\\yt-shorts-kit python build_storm_cloud.py
"""
import sys
from pathlib import Path

import short_build as sb
from background_generator import generate_backgrounds

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_storm"
SLUG = "storm_cloud"
SPEED = 0.88

STORM_PROMPTS = [
    "vertical 9:16 cinematic wide view of a dark supercell thundercloud over a flat prairie at dusk, a tiny distant person standing in the field, low horizon, dramatic blue-grey light, no text, no watermark",
    "vertical 9:16 extreme close-up of a turbulent dark cloud wall rotating above, heavy layers and a soft rain shaft, no ground, no people, no text, no watermark",
    "vertical 9:16 low-angle view looking straight up into a towering storm cloud column, broad grey updraft shape, faint lightning inside, no people, no text, no watermark",
    "vertical 9:16 storm base with a dense rain shaft falling over dark fields, distant hills, cool blue light, no people, no text, no watermark",
    "vertical 9:16 close-up of swelling cumulonimbus towers lit from behind by late sun, silver edges, deep shadows, no ground, no people, no text, no watermark",
    "vertical 9:16 cinematic fading supercell at twilight over an empty field, a tiny distant person at the edge of the frame, warm horizon glow, no text, no watermark",
]
STORM_SEEDS = [20271201, 20271202, 20271203, 20271204, 20271205, 20271206]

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


# ---------- episode-specific annotations (overlay, not background) ----------

def draw_calm(d):
    sb.arrow(d, (540, 1180), (540, 760), (120, 220, 255, 235))
    sb.arrow(d, (330, 1150), (360, 850), (110, 200, 245, 200), 8, 18)
    sb.arrow(d, (750, 1150), (720, 850), (110, 200, 245, 200), 8, 18)
    d.rounded_rectangle([380, 620, 700, 760], radius=20, fill=(2, 18, 45, 225))
    sb.fit_text(d, "280 km/h", 400, 660, 52, "Bold", (255, 240, 180, 255), 280)


def draw_cell(d):
    sb.arrow(d, (390, 1230), (390, 620), (120, 220, 255, 235))
    sb.arrow(d, (700, 620), (700, 1230), (255, 180, 150, 210))
    for x, y in [(300, 900), (340, 760), (470, 1000), (620, 830), (760, 1050)]:
        d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=(225, 245, 255, 230))
    sb.fit_text(d, "warm, moist air", 120, 1300, 38, "Regular", (205, 235, 255, 245), 390)


def draw_speed(d):
    d.line([(540, 1320), (540, 480)], fill=(255, 255, 255, 90), width=8)
    for y in range(520, 1300, 130):
        d.line([(510, y), (570, y)], fill=(255, 255, 255, 140), width=5)
    sb.arrow(d, (540, 1150), (540, 480), (255, 205, 120, 245), 16, 30)
    d.rounded_rectangle([300, 900, 780, 1030], radius=24, fill=(2, 18, 45, 225))
    sb.fit_text(d, "280 km/h", 330, 930, 72, "Bold", (255, 240, 180, 255), 430)


def draw_hold(d):
    sb.arrow(d, (540, 1300), (540, 620), (120, 220, 255, 235))
    for x, y, r in [(420, 760, 16), (650, 820, 12), (500, 940, 14),
                    (640, 1010, 18), (390, 1070, 11)]:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(230, 245, 255, 240))
    sb.arrow(d, (250, 900), (250, 1160), (255, 170, 150, 225), 10, 22)
    sb.fit_text(d, "weight", 130, 1190, 34, "Regular", (255, 195, 175, 245), 240)


def draw_summary(d):
    d.rounded_rectangle([100, 700, 500, 1110], radius=28, fill=(10, 60, 90, 220))
    d.rounded_rectangle([580, 700, 980, 1110], radius=28, fill=(55, 30, 55, 220))
    sb.fit_text(d, "We can say", 130, 760, 46, "Bold", (220, 245, 255, 255), 330)
    sb.fit_text(d, "Wind holds water up", 130, 860, 36, "Medium", (255, 255, 255, 245), 330)
    sb.fit_text(d, "Not in sources", 610, 760, 46, "Bold", (255, 225, 210, 255), 340)
    sb.fit_text(d, "Water amount", 610, 860, 36, "Medium", (255, 255, 255, 245), 340)


def draw_final(d):
    draw_calm(d)


DRAW = {"calm": draw_calm, "cell": draw_cell, "speed": draw_speed,
        "hold": draw_hold, "summary": draw_summary, "final": draw_final}


# ---------- build ----------

def generate_background():
    """Generate six distinct moving AI clips and their gate sample frames."""
    entries = generate_backgrounds(STORM_PROMPTS, STORM_SEEDS, AI_BG, sb.ffmpeg())
    print("BACKGROUND_CLIPS", [str(AI_BG / f"clip{i}.mp4") for i in range(1, 7)])
    print("GENERATION_RECORD", str(AI_BG / "generation_record.json"))
    return entries


def build():
    clips = sb.check_background_gate(AI_BG, 6)
    audio, starts, duration = sb.make_narration(SCENES, SLUG, speed=SPEED)
    sb.write_srt(SCENES, starts, duration, OUT / f"{SLUG}.srt")
    lengths = sb.scene_lengths(starts, duration)
    sb.check_lengths(lengths)
    final_at = starts[4] + 1.8
    assert starts[4] < final_at < duration
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"{SLUG}_overlay{i + 1}.png"
        sb.draw_scene_overlay(scene, overlay, draw=DRAW[scene["kind"]])
        scene_out = OUT / f"{SLUG}_scene{i + 1}.mp4"
        if i + 1 < len(SCENES):
            sb.render_scene(clips[i], overlay, lengths[i], scene_out)
            scene_videos.append(scene_out)
        else:
            # Last narration line splits at final_at: scene clip first, then
            # the restated final card on the sixth clip (concat order = playback).
            sb.render_scene(clips[i], overlay, final_at - starts[i], scene_out)
            scene_videos.append(scene_out)
            final_overlay = OUT / f"{SLUG}_overlay6.png"
            sb.draw_scene_overlay(FINAL_CARD, final_overlay, draw=DRAW["final"])
            final_scene = OUT / f"{SLUG}_scene6.mp4"
            sb.render_scene(clips[5], final_overlay, duration - final_at, final_scene)
            scene_videos.append(final_scene)
    list_path = OUT / f"{SLUG}_list.txt"
    sb.write_concat_list(scene_videos, list_path)
    final = OUT / f"{SLUG}_fv.mp4"
    sb.mux_final(list_path, audio, final)
    words = sb.word_count(SCENES)
    print("VIDEO", final)
    print("WORDS", words)
    print("SCENE_STARTS", starts)
    print("DURATION", duration)
    print("FINAL_CARD_AT", final_at)
    # This cut is the recorded 25-28 s Ask Studio length test (SPEC.md §2 exception).
    sb.check_duration(duration, 25.0, 28.0)


if __name__ == "__main__":
    if "--generate-bg" in sys.argv:
        generate_background()
    else:
        build()
