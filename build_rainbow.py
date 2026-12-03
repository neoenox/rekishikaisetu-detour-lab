"""Build the fifth Short: why rainbows appear after rain.

Rebuilt on 2026-12-03 for the held 2026-12-11 21:30 JST slot. The background
layer is seven distinct moving AI-generated clips (six scenes plus a second
opening shot); bgN.png files are only samples for the distinctness gate. The
first scene cuts from rain to the bow at 1.2 s so the first visual change lands
before 2 s. The two-line keyword caption layout is unchanged.

Narration and assembly go through ``shorts_pipeline`` (the standard pipeline —
see IMPLEMENTATION_MAP.md).

Sources re-opened on 2026-12-03:
  Met Office  https://weather.metoffice.gov.uk/learn-about/weather/optical-effects/rainbows
  NOAA NESDIS https://www.nesdis.noaa.gov/about/k-12-education/optical-phenomena/what-causes-rainbow
Script: out_en/rainbow_script.md
"""
import subprocess
import sys
from pathlib import Path

import shorts_pipeline as sp
from background_generator import generate_backgrounds

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_rainbow"
SLUG = "rainbow"
SPEED = 0.88

AI_PROMPTS = [
    "vertical 9:16 rain shower ending over a wet green field at dusk, water dripping from grass blades, dark clouds breaking, no rainbow yet, soft grey light, no people, no text, no watermark",
    "vertical 9:16 macro close-up of a single clear water droplet on a green leaf, sunlight entering the drop, faint prism colors along the edge, dark blurred background, no people, no text, no watermark",
    "vertical 9:16 sunlight passing through a hanging water droplet and splitting into a small color spectrum on a dark surface, macro, sharp caustic, no people, no text, no watermark",
    "vertical 9:16 close-up of light bending and reflecting inside a transparent water droplet, bright internal reflection, dark blue background, macro, no people, no text, no watermark",
    "vertical 9:16 full rainbow arc over a wet field after rain, red band on the outside and violet inside, dark storm clouds behind, low horizon, no people, no text, no watermark",
    "vertical 9:16 wide view of a rainbow rising over a calm wet meadow, soft rain still falling in the distance, dark clouds parting, no people, no text, no watermark",
    "vertical 9:16 close-up of a rainbow's color bands over a dark wet field, red on the outer edge and violet inside, soft rain, no people, no text, no watermark",
]
AI_SEEDS = [20271211, 20271212, 20271213, 20271214, 20271215, 20271216, 20271217]

SCENES = [
    {"narr":"A rainbow needs the Sun behind you. Yet the bow appears in front.","big":"Sun behind you","sub":"Bow in front","src":"NOAA","clips":(1, 6),"cut":1.2,"captions":["Sun behind you","Bow in front"]},
    {"narr":"This is bending, not scattering — a different trick from the sky.","big":"Bending","sub":"Not scattering","src":"NOAA","clip":2,"captions":["Bending not scattering","A different trick"]},
    {"narr":"Met Office says sunlight holds many colors. Combined, they look white to us.","big":"Many colors","sub":"White when combined","src":"Met Office","clip":3,"captions":["Many colors","White together — Met Office"]},
    {"narr":"NOAA says light bends in the drop, bounces inside, and splits into colors.","big":"Bend and bounce","sub":"Colors split in the drop","src":"NOAA","clip":4,"captions":["Bend + bounce","Colors split — NOAA"]},
    {"narr":"NOAA says red sits on top and violet below.","big":"Red top / violet below","sub":"NOAA","src":"NOAA","clip":5,"captions":["Red top / violet below","NOAA"]},
    {"narr":"We cannot say yet how many colors there are. We did not check the original paper. Same rain, new colors.","big":"What we cannot say","sub":"How many colors?","src":"NOAA / Met Office","clip":7,"captions":["Colors: not counted","Original paper: not checked"]},
]


def render_two_shot(first_idx, second_idx, cut, length, overlay, scene_out):
    """Cut from one moving clip to another inside the first scene."""
    first = AI_BG / f"clip{first_idx}.mp4"
    second = AI_BG / f"clip{second_idx}.mp4"
    second_length = max(0.1, length - cut)
    cmd = [
        sp.ffmpeg(), "-y", "-stream_loop", "-1", "-i", str(first),
        "-stream_loop", "-1", "-i", str(second), "-i", str(overlay),
        "-filter_complex",
        f"[0:v]scale={sp.W}:{sp.H}:force_original_aspect_ratio=increase,crop={sp.W}:{sp.H},"
        f"fps={sp.FPS},trim=duration={cut:.3f},setpts=PTS-STARTPTS[a];"
        f"[1:v]scale={sp.W}:{sp.H}:force_original_aspect_ratio=increase,crop={sp.W}:{sp.H},"
        f"fps={sp.FPS},trim=duration={second_length:.3f},setpts=PTS-STARTPTS[b];"
        f"[a][b]concat=n=2:v=1:a=0[bg];[bg][2:v]overlay=0:0[v]",
        "-map", "[v]", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-r", str(sp.FPS), str(scene_out),
    ]
    subprocess.run(cmd, check=True, capture_output=True)


def generate_background():
    """Generate seven distinct moving AI clips and their gate sample frames."""
    entries = generate_backgrounds(AI_PROMPTS, AI_SEEDS, AI_BG, sp.ffmpeg())
    print("BACKGROUND_CLIPS", [str(AI_BG / f"clip{i}.mp4") for i in range(1, 8)])
    print("GENERATION_RECORD", str(AI_BG / "generation_record.json"))
    return entries


def build():
    clips = sp.check_background_gate(AI_BG, 7)
    # The script changed, so cached per-scene WAVs and timings are stale.
    for wav in OUT.glob(f"{SLUG}_scene*.wav"):
        wav.unlink()
    (OUT / f"{SLUG}_scene_starts.json").unlink(missing_ok=True)
    audio, starts, duration = sp.make_audio(SCENES, SLUG, speed=SPEED, force=True)
    sp.make_srt(SCENES, starts, duration, OUT / f"{SLUG}.srt")
    lengths = sp.check_scene_lengths(starts, duration)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"{SLUG}_overlay{i + 1}.png"
        sp.scene_overlay_png(scene, overlay)
        out_clip = OUT / f"{SLUG}_scene{i + 1}.mp4"
        dur = lengths[i]
        if "clips" in scene:
            render_two_shot(scene["clips"][0], scene["clips"][1], scene["cut"],
                            dur, overlay, out_clip)
        else:
            sp.render_scene(clips[scene["clip"] - 1], overlay, dur, out_clip)
        scene_videos.append(out_clip)
    final = OUT / f"{SLUG}_fv.mp4"
    sp.mux_final(scene_videos, audio, final,
                 list_path=OUT / f"{SLUG}_list.txt")
    print("VIDEO", final)
    print("WORDS", sp.word_count(SCENES))
    sp.check_duration(duration)


if __name__ == "__main__":
    if "--generate-bg" in sys.argv:
        generate_background()
    else:
        build()
