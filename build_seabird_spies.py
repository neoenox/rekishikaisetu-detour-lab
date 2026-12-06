import json
import shutil
import sys
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_seabird_spies"
FALLBACK = AI_BG / "fallback_pool"
CHECKED_CLIPS = [ROOT / "assets" / "ai_stars" / ("clip%d.mp4" % i) for i in (1,2,3,4,5)]
W, H = sp.W, sp.H

AI_PROMPTS = [
    "vertical 9:16 northern gannet in flight over open ocean, white seabird with black wingtips, distant cargo ship on horizon, cinematic photorealistic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 close-up of a tiny audio recorder attached to a seabird back, ocean waves below, shallow depth of field, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 Balearic shearwater gliding low over dark ocean waves at dusk, slender seabird, cinematic photorealistic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 cargo ship on open sea seen from above, faint digital tracking lines and AIS signal icons, satellite-style view, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 split composition: seabird in flight on left, translucent data panel with tracking gaps on right, ocean background, cinematic, no people, no text, no letters, no watermark, no logos",
    "vertical 9:16 wide ocean horizon at twilight, faint vessel silhouettes with missing tracking markers, atmospheric, cinematic photorealistic, no people, no text, no letters, no watermark, no logos",
]
AI_SEEDS = [2026120701, 2026120702, 2026120703, 2026120704, 2026120705, 2026120706]

SCENES = [
    {"narr": "Oxford researchers found more than thirty-two percent of vessel sounds heard by northern gannets had no public tracking match.",
     "big": "1 in 3+", "sub": "no tracking match - Oxford", "src": "Source: Oxford",
     "captions": ["1 in 3+ vessel audio detections", "no tracking match - Oxford"]},
    {"narr": "Oxford says tiny audio recorders on the birds caught the sound.",
     "big": "Tiny audio recorder", "sub": "University of Oxford", "src": "Source: Oxford",
     "captions": ["Tiny audio recorder", "University of Oxford"]},
    {"narr": "For Balearic shearwaters, more than twelve percent of vessel sounds had no public match, Oxford says.",
     "big": "Another seabird", "sub": "over 1 in 10 - Oxford", "src": "Source: Oxford",
     "captions": ["Another seabird", "over 1 in 10 - Oxford"]},
    {"narr": "Some vessels need not send AIS signals. Tracking can fail or be switched off, Oxford says.",
     "big": "AIS not required", "sub": "gaps / switched off - Oxford", "src": "Source: Oxford",
     "captions": ["AIS not required", "gaps / switched off - Oxford"]},
    {"narr": "Birds reveal tracking gaps. Oxford cannot say why, or if bycatch occurred.",
     "big": "Can say: tracking gaps", "sub": "Cannot say: why / bycatch", "src": "Source: Oxford",
     "captions": ["Can say: tracking gaps", "Cannot say: why / bycatch"]},
    {"narr": "Some vessels were heard, but not found in tracking records.",
     "big": "Heard, not tracked", "sub": "tracking gaps", "src": "Source: Rutter et al.",
     "captions": ["Heard, not tracked", "tracking gaps"]},
]


def prepare_fallback():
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
    from background_generator import generate_backgrounds
    entries = generate_backgrounds(AI_PROMPTS, AI_SEEDS, AI_BG, sp.ffmpeg(),
                                   fallback_pool=FALLBACK, frame_seconds=1.0)
    for e in entries:
        print("BG", e["index"], e.get("source"), e.get("error") or "")
    return entries


def ensure_backgrounds():
    clips = sp.check_background_gate(AI_BG, len(SCENES))
    record_path = AI_BG / "generation_record.json"
    recorded = {}
    if record_path.is_file():
        for entry in json.loads(record_path.read_text(encoding="utf8")).get("entries", []):
            if entry.get("clip"):
                recorded[entry["index"]] = Path(entry["clip"])
    used_sources = set()
    for i in range(1, len(SCENES) + 1):
        target = AI_BG / ("clip%d.mp4" % i)
        if target.is_file():
            continue
        source = recorded.get(i)
        if source is None or not source.is_file() or source.resolve() in used_sources:
            source = next((c for c in CHECKED_CLIPS
                           if c.is_file() and c.resolve() not in used_sources), None)
        if source is None:
            raise FileNotFoundError("no moving background available for scene %d" % i)
        shutil.copyfile(source, target)
        used_sources.add(source.resolve())
        print("SCENE_CLIP", i, source.name)
    return clips


def build(force=False):
    clips = ensure_backgrounds()
    audio, starts, duration = sp.make_audio(
        SCENES, "seabird_spies", speed=sp.SPEED, force=force)
    sp.make_srt(SCENES, starts, duration, OUT / "seabird_spies.srt")
    lengths = sp.check_scene_lengths(starts, duration)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        overlay = OUT / ("seabird_spies_overlay%d.png" % (i + 1))
        sp.chrome_png(scene["big"], scene["sub"], scene["src"],
                      scene["captions"], overlay)
        out_clip = OUT / ("seabird_spies_scene%d.mp4" % (i + 1))
        sp.render_scene(clips[i], overlay, lengths[i], out_clip)
        scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "seabird_spies.mp4"
    sp.mux_final(scene_videos, audio, final,
                 list_path=OUT / "seabird_spies_list.txt")
    print("VIDEO", final)
    sp.report_audio(SCENES, starts, duration, lengths)


if __name__ == "__main__":
    if "--prepare-fallback" in sys.argv:
        prepare_fallback()
    elif "--generate-bg" in sys.argv:
        generate_background()
    elif "--audio-check" in sys.argv:
        _, starts, duration = sp.make_audio(
            SCENES, "seabird_spies", speed=sp.SPEED,
            force="--force-audio" in sys.argv)
        sp.report_audio(SCENES, starts, duration,
                        sp.scene_lengths(starts, duration))
        sp.check_duration(duration)
    else:
        build(force="--force-audio" in sys.argv)
