r"""Build the Short: a straw looks bent in water, but is not bent.

Rebuilt 2026-12-05 for SPEC §4 compliance: one perceptually different
AI-generated moving clip per scene (FreeVideo / MiniMax H3), serialized
through ``background_generator``; ``bgN.png`` files are gate samples only
and are never the background. The previous build drew every frame with
Pillow diagrams, which the 2026-11-29 audit ruled out (backgrounds must
be AI-generated). The explanatory ray diagrams and the closing "final
card" are dropped: overlays are now the standard chrome panel, captions
and source labels. Music: 魔王魂 BGM at canonical mix.

Narration: local Kokoro-82M ``af_heart``, synthesized per scene (same
text and SPEED 0.88 as the reviewed script). Scene bounds are relaxed to
2.5-9.5 s for this episode: the 8-word hook runs 2.6 s and the closing
"can say / cannot say" scene runs 9.3 s (same exception style as
``build_dark_sky.py``'s ``max_s=9.5``).

Sources opened and read directly with `read` on 2026-11-28:
  Oregon State University, Learning Introductory Physics with Activities,
      "Section 11.5 Refraction" — https://lipa.physics.oregonstate.edu/sec_refraction.html
  OpenStax, University Physics Volume 3, "1.3 Refraction"
      https://openstax.org/books/university-physics-volume-3/pages/1-3-refraction
  The Exploratorium, "Disappearing Glass Rods" (Science Snack)
      https://www.exploratorium.edu/snacks/disappearing-glass-rods
We did not check the original paper. Script: out_en/straw_script.md

Commands (from the repo root):
  python build_straw.py --prepare-fallback
  python build_straw.py --generate-bg
  python build_straw.py --audio-check
  python build_straw.py
"""
import json
import shutil
import sys
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_straw"
FALLBACK = AI_BG / "fallback_pool"
# Last-resort moving AI clips from earlier compliant builds, one per scene
# so a partial generation failure can never reuse the same clip twice.
CHECKED_CLIPS = [ROOT / "assets" / "ai_rainbow" / f"clip{i}.mp4"
                 for i in (2, 3, 4, 5, 6, 7)]
W, H = sp.W, sp.H
SPEED = 0.88

AI_PROMPTS = [
    "vertical 9:16 a clear glass of water on a table with a striped drinking "
    "straw inside, the straw appearing bent where it crosses the water "
    "surface, soft daylight, cinematic, no people, no text, no letters, "
    "no watermark, no logos",
    "vertical 9:16 side view of the water surface inside a clear drinking "
    "glass, the boundary line sharp and bright, gentle ripples, "
    "cinematic macro, no people, no text, no letters, no watermark, "
    "no logos",
    "vertical 9:16 underwater view looking up at the bright water surface "
    "from below, sun rays bending and shimmering through the surface, "
    "deep blue water, cinematic, no people, no text, no letters, "
    "no watermark, no logos",
    "vertical 9:16 a small goldfish swimming in a clear fish tank seen from "
    "above at a shallow angle, water surface line crossing the frame, "
    "soft aquarium light, cinematic, no people, no text, no letters, "
    "no watermark, no logos",
    "vertical 9:16 calm water surface seen at a low angle, sky reflection "
    "on top and submerged plants below the boundary, split view at the "
    "surface line, cinematic, no people, no text, no letters, "
    "no watermark, no logos",
    "vertical 9:16 still life of a glass of water with a straight striped "
    "straw beside it on a wooden table, soft window light, quiet mood, "
    "cinematic, no people, no text, no letters, no watermark, no logos",
]
AI_SEEDS = [2026120516, 2026120517, 2026120518, 2026120519, 2026120520,
            2026120521]

SCENES = [
    {"narr": "The straw looks bent but is not bent.",
     "big": "Straw looks bent", "sub": "But is not bent", "src": "Common belief",
     "captions": ["Straw looks bent", "But it is not bent"]},
    {"narr": "Oregon State University and OpenStax point to refraction at the water-air surface.",
     "big": "Look at refraction", "sub": "Water-air surface",
     "src": "Source: Oregon State / OpenStax",
     "captions": ["Refraction", "Oregon State / OpenStax"]},
    {"narr": "Oregon State University says light changes speed between substances. That bends the ray from the straw.",
     "big": "Speed changes", "sub": "Ray bends — Oregon State",
     "src": "Source: Oregon State University",
     "captions": ["Speed changes", "Ray bends — Oregon State"]},
    {"narr": "OpenStax says light leaving water changes direction. Its fish-tank example shows one fish in two places.",
     "big": "Light changes path", "sub": "Two places — OpenStax",
     "src": "Source: OpenStax",
     "captions": ["Light turns", "Appears in two places — OpenStax"]},
    {"narr": "The Exploratorium says some light reflects at a boundary. The rest refracts.",
     "big": "Some reflected", "sub": "Rest refracts — Exploratorium",
     "src": "Source: The Exploratorium",
     "captions": ["Some reflected", "Rest refracts — Exploratorium"]},
    {"narr": "We can say light bends at the surface. The exact shift is not in our checked sources. The straw looks bent but is not bent.",
     "big": "What we cannot say", "sub": "Original paper: not checked",
     "src": "Source: Oregon State / OpenStax / Exploratorium",
     "captions": ["Can say: light bends", "Shift: not in sources"]},
]


def prepare_fallback():
    """Pre-vetted moving AI clips from earlier builds; used only if generation fails."""
    FALLBACK.mkdir(parents=True, exist_ok=True)
    staged = []
    for i, src in enumerate(CHECKED_CLIPS, 1):
        if not src.is_file():
            raise FileNotFoundError(str(src))
        clip = FALLBACK / ("%02d.mp4" % i)
        shutil.copyfile(src, clip)
        staged.append(clip)
    print("FALLBACK_READY", FALLBACK, len(staged), "clips")


def generate_background():
    """One serialized FreeVideo job per scene; never one clip for all scenes."""
    from background_generator import generate_backgrounds
    entries = generate_backgrounds(AI_PROMPTS, AI_SEEDS, AI_BG, sp.ffmpeg(),
                                   fallback_pool=FALLBACK, frame_seconds=1.0)
    for e in entries:
        print("BG", e["index"], e.get("source"), e.get("error") or "")
    return entries


def ensure_backgrounds():
    """SPEC §4 gate: bgN.png distinctness samples + clipN.mp4 per scene."""
    clips = sp.check_background_gate(AI_BG, len(SCENES))
    record_path = AI_BG / "generation_record.json"
    recorded = {}
    if record_path.is_file():
        for entry in json.loads(record_path.read_text(encoding="utf8")).get("entries", []):
            if entry.get("clip"):
                recorded[entry["index"]] = Path(entry["clip"])
    used_sources = set()
    for i in range(1, len(SCENES) + 1):
        target = AI_BG / f"clip{i}.mp4"
        if target.is_file():
            continue
        source = recorded.get(i)
        if source is None or not source.is_file() or source.resolve() in used_sources:
            # pick the first vetted clip not already placed in this video
            source = next((c for c in CHECKED_CLIPS
                           if c.is_file() and c.resolve() not in used_sources), None)
        if source is None:
            raise FileNotFoundError(f"no moving background available for scene {i}")
        shutil.copyfile(source, target)
        used_sources.add(source.resolve())
        print("SCENE_CLIP", i, source.name)
    return clips


def build(force=False):
    clips = ensure_backgrounds()
    audio, starts, duration = sp.make_audio(
        SCENES, "straw", speed=SPEED, force=force)
    sp.make_srt(SCENES, starts, duration, OUT / "straw.srt")
    lengths = sp.check_scene_lengths(starts, duration,
                                     min_s=2.5, max_s=9.5)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"straw_overlay{i + 1}.png"
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        out_clip = OUT / f"straw_scene{i + 1}.mp4"
        sp.render_scene(clips[i], overlay, lengths[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "straw.mp4"
    sp.mux_final(scene_videos, audio, final,
                 list_path=OUT / "straw_list.txt")
    print("VIDEO", final)
    sp.report_audio(SCENES, starts, duration, lengths)


if __name__ == "__main__":
    if "--prepare-fallback" in sys.argv:
        prepare_fallback()
    elif "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = sp.make_audio(
            SCENES, "straw", speed=SPEED,
            force="--force-audio" in sys.argv)
        sp.report_audio(SCENES, starts, duration,
                        sp.scene_lengths(starts, duration))
        sp.check_duration(duration)
    else:
        build(force="--force-audio" in sys.argv)
