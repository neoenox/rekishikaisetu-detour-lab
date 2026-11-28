"""Review a finished video with this project's English prompt (not the shared ytkit prompt).

usage:
  PYTHONPATH=E:/yt-shorts-kit python review_video_local.py out_en/storm_cloud_fv.mp4 --slug storm_cloud --script out_en/storm_cloud_script.md
  PYTHONPATH=E:/yt-shorts-kit python review_video_local.py out_en/storm_cloud_fv.mp4 --dry-run
"""
import argparse
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
os.environ.setdefault('PYTHONIOENCODING', 'utf8')

from ytkit.review.browser import submit_video

PROMPT_DOC = ROOT / 'AI_REVIEW_PROMPT.md'


def load_prompt():
    """Take the first ```text block under section 4 of AI_REVIEW_PROMPT.md."""
    text = PROMPT_DOC.read_text(encoding='utf8')
    start = text.index('## 4. 差し替え文案（完成動画レビュー用）')
    fence = text.index('```text', start)
    end = text.index('```', fence + len('```text'))
    return text[fence + len('```text'):end].strip()


def script_context(path):
    """Source table + script only; the rest of the script file is not needed."""
    text = Path(path).read_text(encoding='utf8')
    start = text.index('## 1. Source check')
    end = text.index('## 3. On-screen keywords')
    return text[start:end].strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video')
    ap.add_argument('--slug', default=None)
    ap.add_argument('--script', default=None)
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()

    prompt = load_prompt()
    if args.script:
        prompt += ('\n\n【台本と出典引用文（このプロジェクトで確認済みの引用）】\n'
                   + script_context(args.script) + '\n')
    answer = submit_video(args.video, prompt, dry_run=args.dry_run, timeout=300)
    if args.dry_run:
        print(answer)
        return 0
    slug = args.slug or Path(args.video).stem
    out = ROOT / 'out_en' / f'review_google_video_{slug}_local.md'
    out.write_text(answer, encoding='utf8')
    print(f'saved {out} ({len(answer)} chars)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
