"""Rebuild moon_fv with the layout and captions adopted from the 2026-11-27 review.

Reuses the existing narration audio and scene timings; does not overwrite moon_fv.mp4.
"""
import json
import subprocess

import build_moon as m

OUT = m.OUT
starts = json.loads((OUT / "moon_scene_starts.json").read_text(encoding="utf8"))
scene_starts = starts["scene_starts"]
duration = starts["audio_duration"]
ends = list(scene_starts[1:]) + [duration]

clips = []
for i, scene in enumerate(m.SCENES):
    overlay = OUT / f"moon_overlay_reviewed{i + 1}.png"
    m.make_overlay(scene, overlay)
    clip = m.FVF / f"clip{scene['clip']}.mp4"
    out_clip = OUT / f"moon_scene_reviewed{i + 1}.mp4"
    dur = ends[i] - scene_starts[i]
    cmd = [
        m.FFMPEG, "-y", "-stream_loop", "-1", "-i", str(clip),
        "-i", str(overlay),
        "-filter_complex",
        f"[0:v]scale={m.W}:{m.H},fps={m.FPS},trim=duration={dur:.3f}[bg];[bg][1:v]overlay=0:0[v]",
        "-map", "[v]", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(m.FPS),
        str(out_clip),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    clips.append(f"file '{out_clip}'")

(OUT / "moon_reviewed_list.txt").write_text("\n".join(clips), encoding="utf8")
bgm = m.ROOT / "assets" / "bgm_maou" / "maou_bgm_piano12.mp3"
final = OUT / "moon_fv_reviewed.mp4"
cmd = [
    m.FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "moon_reviewed_list.txt"),
    "-i", str(OUT / "moon_narration.wav"), "-i", str(bgm),
    "-filter_complex",
    "[1:a]volume=1.0[narr];[2:a]volume=0.10[bg];[narr][bg]amix=inputs=2:duration=first:dropout_transition=0,loudnorm=I=-14:TP=-1.5:LRA=11[mix]",
    "-map", "0:v:0", "-map", "[mix]",
    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(final),
]
subprocess.run(cmd, check=True, capture_output=True)
print("VIDEO", final)
