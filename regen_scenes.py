"""Regenerate specific background scenes that fell back to pool clips.

Usage: python regen_scenes.py slug:idx [slug:idx ...]
Enqueues directly on the FreeVideo queue (FIFO) — the queue-busy guard in
background_generator is bypassed on purpose for targeted reruns.
"""
import importlib
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, r"E:\yt-shorts-kit")
from ytkit import freevideo  # noqa: E402

from background_generator import FV_OUTPUT, PROFILE, _frame  # noqa: E402


def regen(slug, idx):
    mod = importlib.import_module(f"build_{slug}")
    prompt = mod.AI_PROMPTS[idx - 1]
    seed = mod.AI_SEEDS[idx - 1]
    out_dir = ROOT / "assets" / f"ai_{slug}"
    target = out_dir / f"bg{idx}.png"
    scene_clip = out_dir / f"clip{idx}.mp4"

    graph = freevideo.graph(prompt, 320, 576, 4.0, seed=seed,
                            quality="fastest", base_steps=4)
    response = freevideo.post("/prompt", {"prompt": graph}, timeout=90)
    pid = response.get("prompt_id")
    if not pid:
        raise RuntimeError(f"no prompt id: {response}")
    result, status = freevideo.wait(pid, limit=1800, poll=15)
    if result is None:
        raise RuntimeError(f"FreeVideo failed: {status}")
    clip = freevideo.video_of(result, output_root=FV_OUTPUT)
    if not clip or not Path(clip).exists():
        raise RuntimeError("FreeVideo produced no mp4")

    import detour_ffmpeg
    ffmpeg = detour_ffmpeg.ffmpeg()
    _frame(ffmpeg, clip, target, 1.0)
    shutil.copyfile(clip, scene_clip)

    record_path = out_dir / "generation_record.json"
    record = json.loads(record_path.read_text(encoding="utf8"))
    for e in record["entries"]:
        if e["index"] == idx:
            e.update({"source": "generated", "prompt": prompt, "seed": seed,
                      "clip": str(clip), "scene_clip": str(scene_clip),
                      "error": None, "regen_at":
                      datetime.now().astimezone().isoformat()})
    record_path.write_text(json.dumps(record, indent=2, ensure_ascii=False),
                           encoding="utf8")
    print(f"REGEN_OK {slug} scene{idx}", flush=True)


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        slug, idx = arg.rsplit(":", 1)
        regen(slug, int(idx))
    print("REGEN_ALL_DONE", flush=True)
