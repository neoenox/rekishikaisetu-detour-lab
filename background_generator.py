"""Generate perceptually distinct moving AI backgrounds: one serialized FreeVideo job per scene.

The background layer must be moving AI-generated video (SPEC.md §4, 2026-12-02),
so the generated clip itself is the asset: it is copied beside the frames as
``clipN.mp4`` for the builder to use. ``bgN.png`` is only the sample frame that
`check_backgrounds` compares; it is never the background media on screen.

On a queue/RAM-guard/connection failure, copies an unused pre-vetted asset from
the fallback pool and records it. A pool still image may only be used as an
explanatory flip-style card, not as a background; when the pool holds no clip
this function raises instead of handing a still back as background media
(SPEC.md §4, AGENT_TEAM.md:38).
"""
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from check_backgrounds import assert_distinct_backgrounds

FV_OUTPUT = Path(r"E:\FreeVideo\runtime\ComfyUI\output")
PROFILE = "320x576, 4.0 s, one pass, quality=fastest, base_steps=4"


def _frame(ffmpeg, clip, target, seconds):
    cmd = [ffmpeg, "-y", "-ss", f"{seconds:.2f}", "-i", str(clip),
           "-frames:v", "1", "-vf", "scale=1080:1920", str(target)]
    subprocess.run(cmd, check=True, capture_output=True)


def generate_backgrounds(prompts, seeds, output_dir, ffmpeg, fallback_pool=None,
                         frame_seconds=1.0):
    """Replace bg1..bgN.png only after every frame passes the distinctness gate."""
    if len(prompts) != len(seeds):
        raise ValueError("prompts and seeds must have the same length")
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    pending = output_dir / "pending"
    pending.mkdir(exist_ok=True)
    pool = Path(fallback_pool) if fallback_pool else output_dir / "fallback_pool"
    record_path = output_dir / "generation_record.json"
    entries = []
    if record_path.is_file():
        previous = json.loads(record_path.read_text(encoding="utf8")).get("entries", [])
    else:
        previous = []
    prior = {e.get("index"): e for e in previous
             if e.get("source") in ("generated", "fallback")}
    used_fallbacks = set()

    sys.path.insert(0, r"E:\yt-shorts-kit")
    from ytkit import freevideo

    for idx, (prompt, seed) in enumerate(zip(prompts, seeds), 1):
        target = pending / f"bg{idx}.png"
        if target.is_file() and idx in prior:
            entries.append(prior[idx])
            continue
        entry = {"index": idx, "prompt": prompt, "seed": seed,
                 "source": None, "status": None, "error": None}
        try:
            running, waiting = freevideo.queue_state()
            entry["queue_before"] = [running, waiting]
            if running or waiting:
                raise RuntimeError(f"FreeVideo queue busy ({running}, {waiting})")
            graph = freevideo.graph(prompt, 320, 576, 4.0, seed=seed,
                                    quality="fastest", base_steps=4)
            response = freevideo.post("/prompt", {"prompt": graph}, timeout=90)
            pid = response.get("prompt_id")
            entry["prompt_id"] = pid
            if not pid:
                raise RuntimeError(f"no prompt id: {response}")
            result, status = freevideo.wait(pid, limit=1800, poll=15)
            entry["status"] = status
            if result is None:
                raise RuntimeError(f"FreeVideo failed: {status}")
            clip = freevideo.video_of(result, output_root=FV_OUTPUT)
            if not clip or not Path(clip).exists():
                raise RuntimeError(f"FreeVideo produced no mp4: {status}")
            _frame(ffmpeg, clip, target, frame_seconds)
            scene_clip = pending / f"clip{idx}.mp4"
            shutil.copyfile(clip, scene_clip)
            entry["source"] = "generated"
            entry["clip"] = str(clip)
            entry["scene_clip"] = str(scene_clip)
        except Exception as exc:
            entry["error"] = f"{type(exc).__name__}: {exc}"
            clips = sorted(p for p in pool.glob("*.mp4") if p not in used_fallbacks)
            if not clips:
                record_path.write_text(json.dumps(
                    {"date": datetime.now().astimezone().date().isoformat(),
                     "profile": PROFILE, "entries": entries + [entry],
                     "result": "stopped_no_fallback_clip"}, indent=2, ensure_ascii=False),
                    encoding="utf8")
                raise RuntimeError(
                    f"background {idx} failed and the pool has no unused AI-generated clip "
                    f"(pool={pool}); a still image cannot be used as a background layer "
                    "(SPEC.md §4). Put checked AI clips in the pool or rerun the generation.") from exc
            fallback_clip = clips[0]
            used_fallbacks.add(fallback_clip)
            scene_clip = pending / f"clip{idx}.mp4"
            shutil.copyfile(fallback_clip, scene_clip)
            _frame(ffmpeg, scene_clip, target, frame_seconds)
            entry["source"] = "fallback"
            entry["fallback_asset"] = str(fallback_clip)
            entry["scene_clip"] = str(scene_clip)
        entries.append(entry)
        record_path.write_text(json.dumps(
            {"date": datetime.now().astimezone().date().isoformat(),
             "profile": PROFILE, "entries": entries, "result": "in_progress"},
            indent=2, ensure_ascii=False), encoding="utf8")

    frames = [pending / f"bg{i}.png" for i in range(1, len(prompts) + 1)]
    assert_distinct_backgrounds(frames)
    for frame in frames:
        shutil.copyfile(frame, output_dir / frame.name)
    for entry in entries:
        scene_clip = entry.get("scene_clip")
        if scene_clip and Path(scene_clip).is_file():
            final_clip = output_dir / Path(scene_clip).name
            shutil.copyfile(scene_clip, final_clip)
            entry["scene_clip"] = str(final_clip)
    record_path.write_text(json.dumps(
        {"date": datetime.now().astimezone().date().isoformat(),
         "profile": PROFILE, "entries": entries, "result": "success"},
        indent=2, ensure_ascii=False), encoding="utf8")
    shutil.rmtree(pending)
    return entries
