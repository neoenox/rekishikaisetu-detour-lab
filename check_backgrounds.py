"""Reject background sets that reuse one generated clip.

This is a pre-build gate, not a substitute for visual review. Since 2026-12-02
the background layer must be moving AI-generated video (SPEC.md §4), so each
background asset passed here is a *sample frame* of that scene's clip: the frame
is evidence of what the scene shows, never the media used on screen.
It downsamples frames to 96x171 grayscale and compares every pair on the full
frame and on the bottom 32% static region. Identical file hashes, a
near-identical static region, or a near-identical full frame mean the scenes do
not have perceptually different backgrounds.
"""
import hashlib
import itertools
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

FULL_MIN = 6.0
STATIC_MIN = 2.0
STATIC_FRACTION = 0.68


def _small(path):
    with Image.open(path) as source:
        img = source.convert("L")
        img.load()
        return img.resize((96, 171), Image.Resampling.BILINEAR)


def _mae(a, b):
    return sum(ImageStat.Stat(ImageChops.difference(a, b)).mean)


def assert_distinct_backgrounds(paths):
    """Raise RuntimeError when any two backgrounds are effectively the same."""
    paths = [Path(p) for p in paths]
    missing = [str(p) for p in paths if not p.is_file()]
    if missing:
        raise RuntimeError("missing background frames: " + ", ".join(missing))

    hashes = [hashlib.sha256(p.read_bytes()).hexdigest() for p in paths]
    if len(set(hashes)) != len(hashes):
        raise RuntimeError("background frames contain duplicate file content")

    small = [_small(p) for p in paths]
    static_box = (0, int(171 * STATIC_FRACTION), 96, 171)
    failures = []
    for i, j in itertools.combinations(range(len(paths)), 2):
        full = _mae(small[i], small[j])
        static = _mae(small[i].crop(static_box), small[j].crop(static_box))
        if full < FULL_MIN or static < STATIC_MIN:
            failures.append(
                f"{paths[i].name} vs {paths[j].name}: full={full:.2f}, "
                f"static={static:.2f} (need full>={FULL_MIN}, static>={STATIC_MIN})"
            )
    if failures:
        raise RuntimeError("backgrounds reuse one composition:\n  " + "\n  ".join(failures))
    return True


def main(argv):
    if not argv:
        print("usage: python check_backgrounds.py <bg1.png> [bg2.png ...]", file=sys.stderr)
        return 2
    try:
        assert_distinct_backgrounds(argv)
    except RuntimeError as exc:
        print("BACKGROUND_CHECK FAIL:", exc, file=sys.stderr)
        return 2
    print("BACKGROUND_CHECK OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
