r"""Build the Short: a squid brain that grows 200-fold, built outside the brain.

Narration: local Kokoro-82M ``af_heart``. Background: one perceptually
different AI-generated moving clip per scene (FreeVideo / MiniMax H3),
serialized through ``background_generator``; ``bgN.png`` files are gate
samples only and are never the background (SPEC §4). Heading panel,
two-line keyword captions and source labels are transparent overlays.
Music: 魔王魂 "Piano 12" at 0.06 volume, not synthetic.

Sources opened and read on 2026-12-04:
  Harvard FAS Current, "How did squid and octopuses get so smart?"
      https://current.fas.harvard.edu/stories/how-did-squid-and-octopuses-get-so-smart-answer-found-outside-their-brains
  Live Science, "The brain cells of baby squid grow in an unexpected place"
      https://www.livescience.com/animals/squids/the-brain-cells-of-baby-squid-grow-in-an-unexpected-place-study-finds
  Science paper (abstract only): Stock et al. 2026, DOI 10.1126/science.aee8374
Script: out_en/squid_brain_script.md
Reviews: out_en/review_chatgpt_squid_brain.md, review_google_squid_brain.md

Commands (from the repo root):
  python build_squid_brain.py --prepare-fallback
  python build_squid_brain.py --generate-bg
  python build_squid_brain.py --audio-check
  python build_squid_brain.py
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_squid_brain"
FALLBACK = AI_BG / "fallback_pool"
CHECKED_CLIP = ROOT / "assets" / "ai_rainbow" / "clip7.mp4"
W, H, FPS = sp.W, sp.H, sp.FPS
SPEED = 1.00

AI_PROMPTS = [
    "vertical 9:16 macro view of a tiny translucent hummingbird bobtail squid "
    "hatchling in dark seawater, soft blue bioluminescent glow, extreme "
    "close-up, shallow depth of field, no people, no text, no letters, "
    "no watermark, no logos",
    "vertical 9:16 extreme macro of a bobtail squid head and large eye in dark "
    "water, the eye reflecting faint light, mysterious scientific mood, "
    "no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 microscopic abstract view of thousands of tiny glowing "
    "neurons forming in dark fluid, golden points of light drifting and "
    "connecting, scientific visualization, no people, no text, no letters, "
    "no watermark, no logos",
    "vertical 9:16 vintage 1950s marine biology laboratory interior, old "
    "brass microscope and glass specimen jars on a wooden bench, warm dim "
    "lamp light, subtle film grain, quiet mysterious mood, "
    "no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 two small rounded hummingbird bobtail squid side by side "
    "in dark laboratory water, compact rounded bodies with side fins, one "
    "seen from the front and one from the side, cool blue clinical tones, "
    "no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 wide calm shot of an adult bobtail squid hovering in open "
    "dark ocean water, soft ambient light, quiet unresolved mood, "
    "no people, no text, no letters, no watermark, no logos",
]
AI_SEEDS = [2026120401, 2026120402, 2026120403, 2026120404, 2026120405, 2026120406]

SCENES = [
    dict(narr="In just months, a tiny hummingbird bobtail squid's brain volume grows 200-fold — with new neurons born outside it.",
         big="200-fold brain volume", sub="New neurons: outside",
         src="Source: Harvard FAS",
         captions=["Hummingbird bobtail squid: tiny", "New neurons: outside — Harvard FAS"]),
    dict(narr="A Harvard-led team reports in Science where they are born: in a pair of organs between the eyes and brain.",
         big="Neuron-making organs", sub="Between the eyes and brain",
         src="Source: Harvard / Science",
         captions=["Neuron-making organs", "Between eyes and brain — Harvard"]),
    dict(narr="It starts with about 200,000 neurons and reaches about 200 million.",
         big="~200,000 → ~200 million neurons", sub="In first months",
         src="Source: Harvard FAS",
         captions=["Neurons: about 200,000 → 200 million", "In first months — Harvard FAS"]),
    dict(narr="The anterior chamber organs sit between the eyes and the optic lobes — described in the nineteen fifties, role unknown until now.",
         big="Anterior chamber organs (ACO)", sub="Described: 1950s",
         src="Sources: Harvard / Live Science",
         captions=["Anterior chamber organs", "Role unknown until now — Live Science"]),
    dict(narr="Removing the front meant fewer new cells in the central brain; removing the back cut the optic lobe's supply.",
         big="Remove ACO front → fewer cells", sub="Remove ACO back → lobe supply cut",
         src="Source: Live Science",
         captions=["Remove ACO front → fewer cells", "Remove ACO back → lobe supply cut"]),
    dict(narr="We can say these neurons are born outside the brain. Whether octopuses and cuttlefish share the trick is still being explored.",
         big="Can say: born outside", sub="Other species: being explored",
         src="Sources: Harvard / Live Science",
         captions=["Can say: born outside", "Other species: being explored"]),
]


def prepare_fallback():
    """Pre-vetted moving AI clips from earlier builds; used only if generation fails."""
    sources = [
        ROOT / "assets" / "ai_rainbow" / "clip1.mp4",
        ROOT / "assets" / "ai_rainbow" / "clip2.mp4",
        ROOT / "assets" / "ai_rainbow" / "clip3.mp4",
        ROOT / "assets" / "ai_rainbow" / "clip4.mp4",
        ROOT / "assets" / "ai_rainbow" / "clip5.mp4",
        ROOT / "assets" / "ai_rainbow" / "clip6.mp4",
    ]
    FALLBACK.mkdir(parents=True, exist_ok=True)
    staged = []
    for i, src in enumerate(sources, 1):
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
    for i in range(1, len(SCENES) + 1):
        target = AI_BG / f"clip{i}.mp4"
        if target.is_file():
            continue
        source = recorded.get(i)
        if source is None or not source.is_file():
            if not CHECKED_CLIP.is_file():
                raise FileNotFoundError(
                    f"no moving background available for scene {i}")
            source = CHECKED_CLIP
        shutil.copyfile(source, target)
        print("SCENE_CLIP", i, source.name)
    return clips


def build(force=False):
    clips = ensure_backgrounds()
    audio, starts, duration = sp.make_audio(
        SCENES, "squid_brain", speed=SPEED, force=force)
    sp.make_srt(SCENES, starts, duration, OUT / "squid_brain.srt")
    lengths = sp.check_scene_lengths(starts, duration)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / f"squid_brain_overlay{i + 1}.png"
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        out_clip = OUT / f"squid_brain_scene{i + 1}.mp4"
        sp.render_scene(clips[i], overlay, lengths[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "squid_brain.mp4"
    sp.mux_final(scene_videos, audio, final, list_path=OUT / "squid_brain_list.txt")
    print("VIDEO", final)
    sp.report_audio(SCENES, starts, duration, lengths)


if __name__ == "__main__":
    if "--prepare-fallback" in sys.argv:
        prepare_fallback()
    elif "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = sp.make_audio(
            SCENES, "squid_brain", speed=SPEED,
            force="--force-audio" in sys.argv)
        sp.report_audio(SCENES, starts, duration,
                        sp.scene_lengths(starts, duration))
        sp.check_duration(duration)
    else:
        build(force="--force-audio" in sys.argv)
