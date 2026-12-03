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
import wave
from pathlib import Path

import shorts_pipeline as sp

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
FVF = ROOT / "assets" / "ocean2500" / "sky"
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

def build():
    audio, starts, duration = load_existing_audio() or sp.make_audio(
        SCENES, "violet", speed=SPEED)
    sp.make_srt(SCENES, starts, duration, OUT / "violet.srt")
    ends = list(starts[1:]) + [duration]
    sp.check_scene_lengths(starts, duration)
    scene_videos = []
    for i, scene in enumerate(SCENES):
        scene_end = ends[i]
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
            sp.chrome_png(part_scene["big"], part_scene["sub"],
                          part_scene["src"], part_scene["captions"], overlay)
            clip = FVF / f"clip{part_scene['clip']}.mp4"
            dur = part_end - part_start
            sp.render_scene(clip, overlay, dur, out_clip)
            scene_videos.append(out_clip)
    sp.check_duration(duration)
    final = OUT / "violet_fv.mp4"
    sp.mux_final(scene_videos, audio, final, list_path=OUT / "violet_list.txt")
    print("VIDEO", final)


if __name__ == "__main__":
    build()




