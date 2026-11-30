import contextlib
import importlib.util
import io
import os
import tempfile
import time
import unittest
import unittest.mock
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("selector", ROOT / "select_video_for_review.py")
selector = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(selector)


class SelectionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.out = Path(self.tmp.name) / "out_en"
        self.out.mkdir()
        self.log = self.out / "video_review_log.md"
        self.log.write_text("# log\n", encoding="utf8")
        patcher_out = unittest.mock.patch.object(selector, "OUT", self.out)
        patcher_log = unittest.mock.patch.object(selector, "LOG", self.log)
        patcher_out.start()
        patcher_log.start()
        self.addCleanup(patcher_out.stop)
        self.addCleanup(patcher_log.stop)

    def run_main(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            selector.main()
        return buf.getvalue().strip()

    def touch(self, name):
        (self.out / name).write_bytes(b"")

    def test_no_candidates(self):
        self.assertEqual(self.run_main(), "NONE")

    def test_selects_final_video(self):
        self.touch("clip_scene1.mp4")
        self.touch("old_reviewed.mp4")
        self.touch("new_fv.mp4")
        self.assertEqual(self.run_main(), f"SELECTED {(self.out / 'new_fv.mp4').resolve()}")

    def test_logged_video_is_excluded(self):
        self.touch("new_fv.mp4")
        today = date.today().isoformat()
        self.log.write_text(f"| {today} | `new_fv.mp4` | done | | |\n", encoding="utf8")
        self.assertEqual(self.run_main(), "NONE")

    def test_dated_review_record_is_excluded(self):
        self.touch("new_fv.mp4")
        today = date.today().isoformat()
        (self.out / "review_google_new_fv.md").write_text(f"# review {today}\n", encoding="utf8")
        self.assertEqual(self.run_main(), "NONE")

    def test_date_suffixed_record_is_excluded(self):
        self.touch("new_fv.mp4")
        today = date.today().isoformat()
        (self.out / f"review_google_new_fv_{today}.md").write_text(
            f"# review {today}\n", encoding="utf8"
        )
        self.assertEqual(self.run_main(), "NONE")
    def test_date_suffixed_record_is_excluded_without_date_in_content(self):
        self.touch("new_fv.mp4")
        today = date.today().isoformat()
        (self.out / f"review_google_new_fv_{today}.md").write_text(
            "# review\n", encoding="utf8"
        )
        self.assertEqual(self.run_main(), "NONE")


    def test_raw_file_is_excluded(self):
        self.touch("new_fv.mp4")
        (self.out / "review_google_new_fv_raw.txt").write_text("raw answer\n", encoding="utf8")
        self.assertEqual(self.run_main(), "NONE")

    def test_log_match_requires_exact_filename(self):
        today = date.today().isoformat()
        self.log.write_text(f"| {today} | `moon_fv.mp4` | done | | |\n", encoding="utf8")
        self.touch("fv.mp4")
        self.assertEqual(self.run_main(), f"SELECTED {(self.out / 'fv.mp4').resolve()}")

    def test_newer_non_fv_wins_over_older_fv(self):
        self.touch("old_fv.mp4")
        self.touch("new_final.mp4")
        newer = time.time() + 5
        os.utime(self.out / "new_final.mp4", (newer, newer))
        self.assertEqual(
            self.run_main(), f"SELECTED {(self.out / 'new_final.mp4').resolve()}"
        )


if __name__ == "__main__":
    unittest.main()
