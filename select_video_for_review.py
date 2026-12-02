"""Pick today's unreviewed finished video for the daily Google AI review.

Prints ``SELECTED <absolute path>`` or ``NONE``. No files are modified.
A video counts as made today when either its creation or modification date is today.
"""
from datetime import date
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
LOG = OUT / "video_review_log.md"
VIDEO_SUFFIXES = {".mp4", ".mov", ".webm", ".mkv"}


def artifact_time(path: Path) -> float:
    stat = path.stat()
    return max(stat.st_ctime, stat.st_mtime)


def artifact_date(path: Path) -> str:
    return date.fromtimestamp(artifact_time(path)).isoformat()


def logged_today(name: str, today: str) -> bool:
    if not LOG.exists():
        return False
    exact = f"`{name}`"
    for line in LOG.read_text(encoding="utf8").splitlines():
        if today in line and exact in line:
            return True
    return False


def reviewed_today(stem: str, today: str) -> bool:
    names = [
        f"review_google_{stem}.md",
        f"review_google_{stem}_{today}.md",
        f"review_google_{stem}_raw.txt",
    ]
    for name in names:
        path = OUT / name
        if not path.exists():
            continue
        if name.endswith("_raw.txt"):
            if artifact_date(path) == today:
                return True
        elif name == f"review_google_{stem}_{today}.md" or today in path.read_text(encoding="utf8"):
            return True
    return False


def main() -> None:
    today = date.today().isoformat()
    explain = "--explain" in sys.argv
    reasons = []
    candidates = []
    for path in OUT.iterdir():
        if not path.is_file() or path.suffix.lower() not in VIDEO_SUFFIXES:
            continue
        if artifact_date(path) != today:
            continue
        name = path.name
        if re.search(r"scene", name, re.IGNORECASE):
            reasons.append(f"skip {name}: scene clip")
            continue
        if name.endswith("_reviewed.mp4"):
            reasons.append(f"skip {name}: derived file")
            continue
        if logged_today(name, today) or reviewed_today(path.stem, today):
            reasons.append(f"skip {name}: already reviewed today")
            continue
        candidates.append(path)
    if not candidates:
        print("NONE")
        if explain:
            print("\n".join(reasons) or "no video created or rewritten today", file=sys.stderr)
        return
    candidates.sort(key=lambda p: (artifact_time(p), p.stem.endswith("_fv")), reverse=True)
    print(f"SELECTED {candidates[0].resolve()}")
    if explain:
        print("\n".join(reasons) or "no exclusions", file=sys.stderr)


if __name__ == "__main__":
    main()
