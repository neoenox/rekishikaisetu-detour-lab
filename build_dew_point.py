"""Build the Short: dew forms when a cool surface brings air to its dew point.

Narration: local Kokoro-82M ``af_heart`` via ``short_build`` (the standard
pipeline — see IMPLEMENTATION_MAP.md). The background layer must be moving
AI-generated video: one distinct ``clipN.mp4`` per scene. The ``bgN.png``
files are only sample frames for the distinctness gate, never the on-screen
background. Heading/source cards, arrows, labels, the can-say split and
two-line keyword captions are transparent overlays; no vector artwork,
hand-drawn scenery, photo, stock image or real footage is the background.
Music: 魔王魂 "Piano 12" at 0.06 volume, not synthetic.

Sources opened directly with ``read`` on 2026-11-30:
  NOAA / National Weather Service, Central Illinois, "Severe Weather Topics,
    Week 3: What is Dewpoint?"
      https://www.weather.gov/ilx/swop-springtopics3
  NOAA / National Weather Service, La Crosse, "Dew Point vs Humidity"
      https://www.weather.gov/arx/why_dewpoint_vs_humidity
  UCAR Center for Science Education, "Humidity"
      https://scied.ucar.edu/learning-zone/how-weather-works/humidity
  NOAA / National Weather Service glossary, "Dew" (corroboration only)
      https://forecast.weather.gov/glossary.php?word=DEW

Script: out_en/dew_point_script.md
Target slot: 2027-03-01 21:30 JST (held for the background rebuild). This build does not upload or schedule.

Optional commands (run in this order):
  PYTHONPATH=E:\\yt-shorts-kit python build_dew_point.py --generate-bg
  PYTHONPATH=E:\\yt-shorts-kit python build_dew_point.py --audio-check
  PYTHONPATH=E:\\yt-shorts-kit python build_dew_point.py
"""
import sys
from pathlib import Path

import short_build as sb
from background_generator import generate_backgrounds

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_dew_point"
SLUG = "dew_point"
SPEED = 0.90

AI_PROMPTS = [
    "vertical 9:16 macro close-up of dew droplets on tall green grass blades at dawn, low angle along the blades, soft cool backlight, blurred green field, calm still camera, no people, no animals, no text, no watermark",
    "vertical 9:16 wide low-angle view of a dew-covered lawn at sunrise, long shadows across many grass tips, pale gold light, thin mist near the ground, no people, no text, no watermark",
    "vertical 9:16 extreme close-up of one large dew drop hanging from a grass tip, dark green blurred field behind, cool morning light, no people, no text, no watermark",
    "vertical 9:16 side view of several grass blades beaded with tiny water drops, strong side lighting, deep green and silver tones, no people, no text, no watermark",
    "vertical 9:16 top-down macro of wet grass blades crossing diagonally, many small droplets, cool blue-green color, soft focus edges, no people, no text, no watermark",
    "vertical 9:16 close-up of droplets reflecting a pale sky on bent grass blades, warm dawn light from the left, dark foreground, no people, no text, no watermark",
    "vertical 9:16 wide sunrise field of dew-covered grass, low horizon and soft golden sky, delicate mist, calm still camera, no people, no text, no watermark",
]
AI_SEEDS = [20271101, 20271102, 20271103, 20271104, 20271105, 20271106, 20271107]

SCENES = [
    {"narr": "Grass does not leak water. Dew comes from air. National Weather Service: air at fifteen degrees Celsius cools to five.",
     "big": "Not leaking water", "sub": "Air 15°C → 5°C — NWS",
     "src": "Source: NWS Central Illinois", "kind": "hook",
     "captions": ["Not leaking water", "Air 15°C → 5°C"]},
    {"narr": "National Weather Service says saturation turns vapor into droplets on cool grass.",
     "big": "Vapor to droplets", "sub": "Saturation — NWS",
     "src": "Source: National Weather Service", "kind": "vapor",
     "captions": ["Vapor → droplets", "Cool grass"]},
    {"narr": "The National Weather Service defines dew point as the temperature for one hundred percent relative humidity.",
     "big": "Dew point", "sub": "100% relative humidity — NWS",
     "src": "Source: NWS La Crosse", "kind": "rh",
     "captions": ["Dew point", "100% relative humidity"]},
    {"narr": "University Corporation for Atmospheric Research says dew on grass comes from vapor, like water on a cool mirror.",
     "big": "Drops from vapor", "sub": "Cool mirror — UCAR",
     "src": "Source: UCAR", "kind": "mirror",
     "captions": ["Drops from vapor", "Cool mirror"]},
    {"narr": "We can say cooled air makes dew. Leaking is not in sources. We did not check the original paper.",
     "big": "What we can say", "sub": "What is not in sources",
     "src": "Original paper: not checked", "kind": "split",
     "captions": ["Cooled air → dew", "Leaking: not in sources"]},
    {"narr": "Dew comes from air. Grass just gets cold.",
     "big": "Dew from air", "sub": "Grass gets cold",
     "src": "Source: NWS / UCAR", "kind": "final",
     "captions": ["Dew from air", "Grass gets cold"]},
]
FINAL_CARD = dict(SCENES[-1], sub="Original paper: not checked",
                  src="Source: NWS / UCAR")


# ---------- episode-specific annotations (overlay, not background) ----------

def droplet(d, x, y, r=10, color=(230, 248, 255, 245)):
    """Annotation marker over a droplet in the AI frame, not a background."""
    d.ellipse([x - r, y - r, x + r, y + r], outline=color, width=5)
    d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=color)


def vapor_dots(d, xs, y, color=(190, 225, 255, 220)):
    for i, x in enumerate(xs):
        yy = y + (i % 2) * 24
        d.ellipse([x - 6, yy - 6, x + 6, yy + 6], outline=color, width=4)


def draw_hook(d):
    droplet(d, 165, 545, 13)
    d.rounded_rectangle([90, 700, 470, 840], radius=24, fill=(5, 30, 60, 225))
    sb.fit_text(d, "air 15°C", 110, 730, 44, "Bold", (255, 240, 190, 255), 340, center=True)
    sb.arrow(d, (300, 700), (240, 585), (255, 220, 140, 235), 12, 26)
    d.rounded_rectangle([585, 700, 990, 840], radius=24, fill=(12, 48, 92, 225))
    sb.fit_text(d, "cools to 5°C", 605, 730, 44, "Bold", (215, 240, 255, 255), 360, center=True)
    sb.arrow(d, (765, 700), (215, 585), (150, 215, 255, 235), 10, 24)
    sb.fit_text(d, "not leaking", 700, 600, 34, "Regular", (210, 235, 255, 245), 260, center=True)


def draw_vapor(d):
    vapor_dots(d, [150, 260, 370], 790)
    sb.fit_text(d, "vapor", 190, 855, 34, "Regular", (190, 230, 255, 245), 240, center=True)
    sb.arrow(d, (420, 800), (620, 670), (255, 220, 140, 235), 12, 26)
    droplet(d, 720, 610, 12)
    sb.fit_text(d, "liquid drops", 620, 490, 38, "Medium", (255, 245, 210, 250), 360, center=True)


def draw_rh(d):
    droplet(d, 185, 560, 12)
    d.rounded_rectangle([515, 730, 990, 930], radius=28, fill=(8, 40, 80, 230))
    sb.fit_text(d, "100%", 545, 755, 66, "Bold", (255, 245, 200, 255), 410, center=True)
    sb.fit_text(d, "relative humidity", 535, 850, 36, "Medium", (215, 240, 255, 250), 430, center=True)
    sb.arrow(d, (750, 730), (230, 600), (150, 215, 255, 235), 11, 26)


def draw_mirror(d):
    d.rounded_rectangle([90, 760, 500, 1140], radius=28, fill=(10, 55, 85, 225))
    d.rounded_rectangle([580, 760, 990, 1140], radius=28, fill=(22, 42, 82, 225))
    sb.fit_text(d, "grass", 110, 800, 46, "Bold", (220, 245, 255, 255), 360, center=True)
    sb.fit_text(d, "cool mirror", 600, 800, 44, "Bold", (225, 235, 255, 255), 360, center=True)
    droplet(d, 295, 970, 13)
    droplet(d, 785, 970, 13)
    sb.fit_text(d, "from vapor", 110, 1060, 36, "Medium", (255, 245, 205, 250), 360, center=True)
    sb.fit_text(d, "from vapor", 600, 1060, 36, "Medium", (255, 245, 205, 250), 360, center=True)
    sb.arrow(d, (500, 950), (580, 950), (255, 210, 130, 235), 10, 22)


def draw_split(d):
    d.rounded_rectangle([90, 760, 500, 1200], radius=28, fill=(10, 60, 90, 225))
    d.rounded_rectangle([580, 760, 990, 1200], radius=28, fill=(55, 30, 55, 225))
    sb.fit_text(d, "We can say", 120, 820, 46, "Bold", (220, 245, 255, 255), 350)
    sb.fit_text(d, "cooled air", 120, 920, 38, "Medium", (255, 255, 255, 245), 350)
    sb.fit_text(d, "makes dew", 120, 1000, 38, "Medium", (255, 255, 255, 245), 350)
    sb.fit_text(d, "Not in sources", 610, 820, 44, "Bold", (255, 225, 210, 255), 350)
    sb.fit_text(d, "grass leaking", 610, 920, 36, "Medium", (255, 255, 255, 245), 350)
    sb.fit_text(d, "water", 610, 1000, 36, "Medium", (255, 255, 255, 245), 350)


def draw_final(d):
    vapor_dots(d, [150, 235, 320], 770)
    sb.arrow(d, (360, 780), (600, 630), (255, 220, 140, 235), 12, 26)
    droplet(d, 720, 570, 12)
    sb.fit_text(d, "air → dew", 600, 450, 38, "Medium", (200, 235, 255, 245), 350, center=True)


DRAW = {"hook": draw_hook, "vapor": draw_vapor, "rh": draw_rh, "mirror": draw_mirror,
        "split": draw_split, "final": draw_final}


# ---------- build ----------

def generate_background():
    """Generate seven distinct moving AI clips and their gate sample frames."""
    entries = generate_backgrounds(AI_PROMPTS, AI_SEEDS, AI_BG, sb.ffmpeg())
    print("BACKGROUND_CLIPS", [str(AI_BG / f"clip{i}.mp4") for i in range(1, 8)])
    print("GENERATION_RECORD", str(AI_BG / "generation_record.json"))
    return entries


def build():
    clips = sb.check_background_gate(AI_BG, 7)
    audio, starts, duration = sb.make_narration(SCENES, SLUG, speed=SPEED)
    sb.write_srt(SCENES, starts, duration, OUT / f"{SLUG}.srt")
    lengths = sb.scene_lengths(starts, duration)
    sb.check_lengths(lengths)
    final_at = starts[5] + 1.8
    assert starts[5] < final_at < duration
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
            # the restated final card (concat order = playback order).
            sb.render_scene(clips[i], overlay, final_at - starts[i], scene_out)
            scene_videos.append(scene_out)
            final_overlay = OUT / f"{SLUG}_overlay7.png"
            sb.draw_scene_overlay(dict(FINAL_CARD, kind="finalcard"), final_overlay,
                                  draw=DRAW["final"])
            final_scene = OUT / f"{SLUG}_scene7.mp4"
            sb.render_scene(clips[6], final_overlay, duration - final_at, final_scene)
            scene_videos.append(final_scene)
    list_path = OUT / f"{SLUG}_list.txt"
    sb.write_concat_list(scene_videos, list_path)
    final = OUT / f"{SLUG}_fv.mp4"
    sb.mux_final(list_path, audio, final)
    sb.report_audio(SCENES, starts, duration, lengths)
    print("FINAL_CARD_AT", final_at)
    sb.check_duration(duration)


if __name__ == "__main__":
    if "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = sb.make_narration(SCENES, SLUG, speed=SPEED)
        sb.report_audio(SCENES, starts, duration, sb.scene_lengths(starts, duration))
    else:
        build()
