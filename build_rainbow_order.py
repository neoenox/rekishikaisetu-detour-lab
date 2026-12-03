"""Build the Short: why a rainbow keeps its color order.

Title: "A Rainbow Keeps Its Colors in Order #Shorts" (no question mark).
Slot: 2026-12-28 21:30 JST. Narration: local Kokoro-82M `af_heart`.
Background: frames from a checked FreeVideo / MiniMax H3 AI clip reused after
the low-memory generation attempt hit the local RAM guard; text, arrows and
panels are overlays on those AI frames.
Music: 魔王魂 "Piano 12", not synthetic, mixed low.

Sources opened directly with `read` on 2026-11-29:
  NOAA NESDIS, "What Causes a Rainbow?" (2 September 2025)
      https://www.nesdis.noaa.gov/about/k-12-education/optical-phenomena/what-causes-rainbow
      "Violet (the shortest wavelength of visible light) bends the most, red
      (the longest wavelength of visible light) bends the least."
      "Violet will be on the bottom and red on the top."
      "The secondary rainbow will have the order of the colors reversed, too,
      with red on the bottom and violet on the top."
  University of Arizona Wyant College of Optical Sciences, "Rainbows"
      https://wp.optics.arizona.edu/oscoutreach/rainbows/
      "Rainbows are always in order of wavelength from longest to shortest:
      red, orange, yellow, green, blue and violet."
  Met Office, "Rainbows: optical wonders"
      https://weather.metoffice.gov.uk/learn-about/weather/optical-effects/rainbows
      "The classic order is red, orange, yellow, green, blue, indigo, and
      violet (ROYGBIV), with red having the longest wavelength and violet
      the shortest." / "a rainbow actually contains a continuous range of
      hues--far more than the human eye can distinguish."
  NASA Science (Webb spectroscopy explainer), corroboration only
      https://science.nasa.gov/mission/webb/science-overview/science-explainers/spectroscopy-101-types-of-spectra-and-spectroscopy/
      "(Rainbows are spectra that appear naturally when sunlight passes
      through water droplets, which act like prisms.)"
All are educational explainer pages, not the original research paper.
**We did not check the original paper.** Parent review rejected the original
"seven classic colors" hook as contradicting the last scene, where the checked
sources list six and seven; the opening now gives no number. No number was
calculated by us.

Usage:
  python build_rainbow_order.py --generate-bg   # one FreeVideo clip + frames
  python build_rainbow_order.py --reuse-existing-bg  # checked AI clip after RAM-guard failure
  python build_rainbow_order.py --measure       # narration timing only
  python build_rainbow_order.py                 # build_final video once
"""
import argparse
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

import shorts_pipeline as sp
from detour_ffmpeg import ffmpeg as _ffmpeg
FFMPEG = _ffmpeg()

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
AI_BG = ROOT / "assets" / "ai_rainbow_order"
W, H, FPS = sp.W, sp.H, sp.FPS
# A checked, previously generated FreeVideo / MiniMax H3 rainbow clip. Used only
# when FreeVideo generation is blocked by the RAM guard (recorded in VIDEO_RAINBOW_ORDER.md).
REUSED_CLIP = ROOT / "assets" / "ocean2500" / "rainbow" / "clip1.mp4"

FV_OUTPUT = Path(r"E:\FreeVideo\runtime\ComfyUI\output")
AI_PROMPT = (
    "Cinematic vertical view of one natural primary rainbow spanning a dark "
    "rainy sky just after a storm, the red outer band clearly above the violet "
    "inner band, a faint second rainbow higher in the sky with its colors "
    "reversed, dark distant hills below, scattered rain droplets in the air, "
    "moody deep blue and charcoal sky, no people, no buildings, no text, "
    "no logos, no drawn graphics, photographic-looking atmosphere but "
    "generated imagery"
)
AI_SEED = 20261228
FRAME_TIMES = [0.3, 1.1, 1.9, 2.7, 3.5, 4.3, 5.1]

SCENES = [
    {"narr": "Classic rainbow colors run red to violet, except the second bow, which flips them.",
     "big": "Classic color order", "sub": "But the second bow flips",
     "src": "Source: NOAA NESDIS", "kind": "hook",
     "captions": ["Red to violet", "Second bow flips"]},
    {"narr": "University of Arizona says wavelength sets the order: longest first.",
     "big": "Always ordered", "sub": "Longest wavelength first",
     "src": "Source: University of Arizona", "kind": "order",
     "captions": ["Longest first", "Same order — UArizona"]},
    {"narr": "A second reflection flips the order. NOAA says violet bends most inside a drop, red least.",
     "big": "Second bounce", "sub": "Violet bends most",
     "src": "Source: NOAA NESDIS", "kind": "bend",
     "captions": ["Second bounce flips", "Violet bends most — NOAA"]},
    {"narr": "Met Office lists red, orange, yellow, green, blue, indigo, violet — and says the colors are continuous.",
     "big": "Seven: ROYGBIV", "sub": "Really: continuous hues",
     "src": "Source: Met Office", "kind": "continuous",
     "captions": ["Seven: ROYGBIV", "Actually continuous"]},
    {"narr": "What we can say: the order follows wavelength, so it repeats.",
     "big": "We can say", "sub": "Wavelength order repeats",
     "src": "Sources: NOAA / UArizona / Met Office", "kind": "say",
     "captions": ["We can say", "Wavelength order"]},
    {"narr": "What we cannot say: an exact band count. Our sources list six and seven. Red on top, violet below, again and again.",
     "big": "We cannot say", "sub": "Exact band count: six or seven",
     "src": "Evidence limit", "kind": "cannot",
     "captions": ["Not in sources", "Exact band count"]},
]

FINAL_CARD = {
    "big": "Red on top, violet below", "sub": "Same order, primary bow",
    "src": "Original paper: not checked", "kind": "final",
    "captions": ["Red on top", "Violet below"],
}


fit_text = sp.fit_text
arrow = sp.arrow


def reuse_checked_clip(reason):
    """Use the checked FreeVideo/MiniMax H3 rainbow clip when generation is blocked."""
    if not REUSED_CLIP.exists():
        raise FileNotFoundError(f"checked AI clip missing: {REUSED_CLIP}")
    dest = AI_BG / "reused_clip.mp4"
    shutil.copyfile(REUSED_CLIP, dest)
    print("DEVIATION", reason, "->", REUSED_CLIP)
    extract_frames(dest)
    return dest


def generate_ai_background():
    """Try one low-memory FreeVideo clip; on RAM/queue failure reuse a checked AI clip."""
    sp.ensure_ytkit()
    from ytkit import freevideo
    AI_BG.mkdir(parents=True, exist_ok=True)
    try:
        print("QUEUE_BEFORE", freevideo.queue_state())
        graph = freevideo.graph(AI_PROMPT, 384, 704, 6.0, seed=AI_SEED,
                                quality="fast", base_steps=6)
        response = freevideo.post("/prompt", {"prompt": graph}, timeout=90)
        pid = response.get("prompt_id")
        if not pid:
            raise RuntimeError(f"FreeVideo did not return a prompt id: {response}")
        print("PROMPT_ID", pid)
        entry, status = freevideo.wait(pid, limit=1800, poll=15)
        if entry is None:
            raise RuntimeError(f"FreeVideo generation failed: {status}")
        clip = freevideo.video_of(entry, output_root=FV_OUTPUT)
        if clip is None or not Path(clip).exists():
            raise RuntimeError(f"FreeVideo produced no mp4: {entry.get('outputs')}")
        dest = AI_BG / "fv_clip.mp4"
        shutil.copyfile(clip, dest)
        print("AI_CLIP", dest)
        extract_frames(dest)
    except Exception as exc:
        # Only another AI-generated FreeVideo/MiniMax H3 clip is allowed as a
        # substitute; vector artwork, photos, stock images and footage are not.
        print("GENERATION_FAILED", repr(exc))
        reuse_checked_clip(f"FreeVideo blocked: {exc}")


def extract_frames(clip):
    AI_BG.mkdir(parents=True, exist_ok=True)
    for idx, t in enumerate(FRAME_TIMES, 1):
        target = AI_BG / f"bg{idx}.png"
        cmd = [FFMPEG, "-y", "-ss", f"{t:.2f}", "-i", str(clip),
               "-frames:v", "1", "-vf", f"scale={W}:{H}", str(target)]
        subprocess.run(cmd, check=True, capture_output=True)
    print("AI_FRAMES", len(FRAME_TIMES), AI_BG)


def ai_background(idx):
    path = AI_BG / f"bg{idx}.png"
    if not path.exists():
        raise FileNotFoundError(
            f"missing AI background frame: {path}. Run --generate-bg first; "
            "no vector or photo substitute is allowed."
        )
    img = Image.open(path).convert("RGBA").resize((W, H), Image.LANCZOS)
    shade = Image.new("RGBA", (W, H), (6, 12, 28, 62))
    return Image.alpha_composite(img, shade)


def draw_hook(d):
    # The reversal belongs to NOAA; the opening deliberately shows no number.
    # No hand-drawn rainbow: the bow in the frame is the only depiction.
    return


def draw_order(d):
    d.rounded_rectangle([110, 1030, 970, 1290], radius=26, fill=(10, 30, 58, 205))
    fit_text(d, "longest wavelength", 145, 1065, 38, "Medium", (255, 220, 200, 245), 520)
    arrow(d, (180, 1165), (860, 1165), (225, 235, 255, 230), 8, 20)
    fit_text(d, "shortest wavelength", 145, 1210, 38, "Medium", (215, 205, 255, 245), 540)


def draw_bend(d):
    # Labels only: arrows over the AI bow would imply a measured direction.
    d.rounded_rectangle([110, 1030, 970, 1290], radius=26, fill=(10, 30, 58, 205))
    fit_text(d, "violet bends most", 145, 1075, 40, "Medium", (215, 205, 255, 245), 560)
    fit_text(d, "red bends least", 145, 1175, 40, "Medium", (255, 220, 200, 245), 520)
    fit_text(d, "NOAA NESDIS", 145, 1245, 30, "Regular", (175, 210, 245, 240), 300)


def draw_continuous(d):
    d.rounded_rectangle([110, 1030, 970, 1290], radius=26, fill=(10, 30, 58, 205))
    fit_text(d, "ROYGBIV", 145, 1065, 42, "Medium", (255, 255, 255, 245), 400)
    fit_text(d, "continuous hues", 145, 1160, 40, "Medium", (215, 235, 255, 245), 520)
    fit_text(d, "Met Office", 145, 1235, 30, "Regular", (175, 210, 245, 240), 280)


def draw_say(d):
    d.rounded_rectangle([100, 880, 980, 1290], radius=28, fill=(10, 60, 90, 220))
    fit_text(d, "We can say", 140, 935, 46, "Bold", (220, 245, 255, 255), 320)
    fit_text(d, "Wavelength order", 140, 1035, 40, "Medium", (255, 255, 255, 245), 470)
    fit_text(d, "It repeats", 140, 1135, 34, "Regular", (255, 255, 255, 235), 300)
    fit_text(d, "NOAA / UArizona / Met Office", 140, 1215, 28, "Regular", (175, 210, 245, 235), 620)


def draw_cannot(d):
    d.rounded_rectangle([100, 850, 980, 1330], radius=28, fill=(55, 30, 55, 225))
    fit_text(d, "We cannot say", 140, 905, 46, "Bold", (255, 225, 210, 255), 340)
    fit_text(d, "Exact band count", 140, 1005, 40, "Medium", (255, 255, 255, 245), 440)
    fit_text(d, "Checked sources: six and seven", 140, 1105, 30, "Regular", (255, 255, 255, 240), 600)
    fit_text(d, "Six: UArizona  /  Seven: Met Office", 140, 1175, 28, "Regular", (215, 230, 255, 235), 640)
    fit_text(d, "Red on top, violet below", 140, 1250, 34, "Medium", (255, 225, 200, 245), 500)


def draw_final(d):
    d.rounded_rectangle([110, 1030, 970, 1290], radius=26, fill=(10, 30, 58, 205))
    fit_text(d, "Sources: NOAA / UArizona / Met Office", 145, 1090, 30,
             "Regular", (220, 235, 255, 245), 720)
    fit_text(d, "Original paper: not checked", 145, 1180, 38,
             "Medium", (255, 235, 210, 255), 700)


DRAW = {"hook": draw_hook, "order": draw_order, "bend": draw_bend,
        "continuous": draw_continuous, "say": draw_say, "cannot": draw_cannot,
        "final": draw_final}


def draw_scene_image(scene, path):
    idx = {"hook": 1, "order": 2, "bend": 3, "continuous": 4,
           "say": 5, "cannot": 6, "final": 7}[scene["kind"]]
    img = ai_background(idx)
    d = ImageDraw.Draw(img, "RGBA")
    DRAW[scene["kind"]](d)
    sp.draw_chrome(d, scene["big"], scene["sub"], scene["src"],
                   scene["captions"], panel="lower")
    img.save(path)


def build():
    audio, starts, duration = sp.make_audio(SCENES, "rainbow_order", out_dir=OUT)
    sp.check_duration(duration)
    scene_durations = sp.check_scene_lengths(starts, duration,
                                             include_last=False)
    sp.make_srt(SCENES, starts, duration, OUT / "rainbow_order.srt")
    ends = list(starts[1:]) + [duration]
    # Keep the uncertainty card up through "Our sources list six and seven".
    final_at = starts[5] + 6.0
    assert starts[5] < final_at < duration
    final_card = OUT / "rainbow_order_overlay7.png"
    draw_scene_image(FINAL_CARD, final_card)
    entries = []
    for i, scene in enumerate(SCENES):
        img = OUT / f"rainbow_order_overlay{i + 1}.png"
        draw_scene_image(scene, img)
        if i + 1 < len(SCENES):
            entries.append((img, ends[i] - starts[i]))
        else:
            entries += [(img, final_at - starts[i]),
                        (final_card, ends[i] - final_at),
                        (final_card, None)]
    sp.write_concat_list(entries, OUT / "rainbow_order_list.txt")

    final = OUT / "rainbow_order_fv.mp4"
    cmd = [
        FFMPEG, "-y", "-f", "concat", "-safe", "0",
        "-i", str(OUT / "rainbow_order_list.txt"),
        "-i", str(audio), "-i", str(sp.BGM),
        "-vf", f"scale={W}:{H},fps={FPS}",
        "-filter_complex", sp.audio_mix_filter(),
        "-map", "0:v:0", "-map", "[mix]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k", "-shortest", str(final),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    words = sum(len(s["narr"].split()) for s in SCENES)
    print("VIDEO", final)
    print("WORDS", words)
    print("SCENE_STARTS", starts)
    print("SCENE_DURATIONS", scene_durations)
    print("DURATION", duration)
    print("FINAL_CARD_AT", final_at)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--generate-bg", action="store_true")
    ap.add_argument("--reuse-existing-bg", action="store_true")
    ap.add_argument("--measure", action="store_true")
    args = ap.parse_args()
    if args.generate_bg:
        generate_ai_background()
    elif args.reuse_existing_bg:
        reuse_checked_clip("recorded FreeVideo RAM-guard failure")
    elif args.measure:
        _, starts, duration = sp.make_audio(SCENES, "rainbow_order", out_dir=OUT)
        print("DURATION", duration)
        print("SCENE_STARTS", starts)
        print("SCENE_DURATIONS", sp.scene_lengths(starts, duration))
    else:
        build()
