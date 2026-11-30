"""Ask Studio に質問する（共通部品 ytkit.review の入口）。

usage:
  python ask_studio.py "どの動画が伸びている？" --slug ocean
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
os.environ.setdefault('PYTHONIOENCODING', 'utf8')

from ytkit.review.__main__ import main

if __name__ == '__main__':
    args = sys.argv[1:]
    if args and not args[0].startswith('-'):
        args = ['studio', args[0]] + args[1:]
    else:
        args = ['studio'] + args
    if '--out-dir' not in args:
        args += ['--out-dir', str(ROOT / 'out_en')]
    raise SystemExit(main(args))
