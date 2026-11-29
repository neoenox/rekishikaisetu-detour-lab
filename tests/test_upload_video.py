import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("upload_video", ROOT / "upload_video.py")
upload_video = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(upload_video)


class UploadVideoTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.out = self.root / "out_en"
        self.out.mkdir()
        (self.root / "channel.toml").write_text(
            '[youtube]\nchannel_id = "UC_LOCAL"\n\n'
            '[hashtags]\nshorts = "#Shorts #CuriousFacts"\n',
            encoding="utf8",
        )
        (self.out / "moon_fv.mp4").write_bytes(b"fake video")
        (self.out / "moon_description.md").write_text(
            '# Description — "Moon test"\n\n'
            '■ Sources\n- ESA — https://www.esa.int/\n'
            'These are secondary explainer pages.\n',
            encoding="utf8",
        )
        patchers = [
            mock.patch.object(upload_video, "ROOT", self.root),
            mock.patch.object(upload_video, "OUT", self.out),
            mock.patch.object(upload_video, "IDS", self.out / "upload_ids.json"),
        ]
        for patcher in patchers:
            patcher.start()
            self.addCleanup(patcher.stop)

    def pack(self):
        return upload_video.build_pack("moon", "Why the Moon looks white #Shorts",
                                       tags="#Shorts #CuriousFacts")

    def test_build_pack_uses_project_artifacts(self):
        pack = self.pack()
        self.assertEqual(pack["title"], "Why the Moon looks white #Shorts")
        self.assertEqual(pack["video"].read_bytes(), b"fake video")
        self.assertEqual(pack["tags"], ["Shorts", "CuriousFacts"])
        self.assertNotIn("# Description", pack["description"])

    def test_placeholder_description_is_rejected(self):
        (self.out / "moon_description.md").write_text(
            '# Description — "Moon test"\n\nA longer version: [VIDEO URL]\n',
            encoding="utf8",
        )
        with self.assertRaisesRegex(ValueError, r"VIDEO URL"):
            self.pack()

    def test_dry_run_sets_private_and_synthetic_disclosure(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            result = upload_video.upload_video(self.pack(), "UC_LOCAL", dry_run=True)
        self.assertTrue(result["dry_run"])
        body = json.loads(buf.getvalue())["body"]
        self.assertEqual(body["status"]["privacyStatus"], "private")
        self.assertTrue(body["status"]["containsSyntheticMedia"])
        self.assertFalse(body["status"]["selfDeclaredMadeForKids"])
        self.assertEqual(body["snippet"]["categoryId"], "27")
        self.assertNotIn("publishAt", body["status"])

    def test_schedule_is_converted_to_utc(self):
        when = (datetime.now(upload_video.JST) + timedelta(days=1)).strftime("%Y-%m-%d %H:%M")
        body = upload_video.build_body(self.pack(), publish_at=upload_video.parse_schedule(when))
        self.assertEqual(body["status"]["privacyStatus"], "private")
        self.assertTrue(body["status"]["publishAt"].endswith("Z"))

    def test_past_schedule_error_checks_year(self):
        with self.assertRaisesRegex(ValueError, "check the year"):
            upload_video.parse_schedule("2026-01-01 21:30")

    def test_existing_video_id_blocks_a_second_upload(self):
        self.out.joinpath("upload_ids.json").write_text(
            json.dumps({"moon": {"video_id": "abc"}}), encoding="utf8"
        )
        with mock.patch.object(upload_video, "service", side_effect=AssertionError("no API call")):
            with self.assertRaisesRegex(RuntimeError, "already uploaded"):
                upload_video.upload_video(self.pack(), "UC_LOCAL")

    def test_main_upload_dry_run_uses_the_api_entry(self):
        with mock.patch.object(upload_video, "upload_video", return_value={"dry_run": True}) as api:
            code = upload_video.main(["upload", "moon", "--title", "Title #Shorts", "--dry-run"])
        self.assertEqual(code, 0)
        self.assertTrue(api.call_args.kwargs["dry_run"])
        self.assertEqual(api.call_args.args[1], "UC_LOCAL")

    def test_schedule_video_updates_status_with_utc_time_and_channel_guard(self):
        yt = mock.Mock()
        yt.channels.return_value.list.return_value.execute.return_value = {
            "items": [{"id": "UC_LOCAL", "snippet": {"title": "Local"}}]
        }
        with mock.patch.object(upload_video, "service", return_value=yt):
            publish_at = upload_video.schedule_video("TtA1aMXxEIM", "2030-01-02 21:30", "UC_LOCAL")
        self.assertEqual(publish_at, "2030-01-02T12:30:00.000Z")
        yt.channels.return_value.list.assert_called_once_with(part="id,snippet", mine=True)
        yt.videos.return_value.update.assert_called_once_with(
            part="status",
            body={"id": "TtA1aMXxEIM",
                  "status": {"privacyStatus": "private",
                             "publishAt": "2030-01-02T12:30:00.000Z"}},
        )

    def test_schedule_video_refuses_wrong_channel_before_update(self):
        yt = mock.Mock()
        yt.channels.return_value.list.return_value.execute.return_value = {
            "items": [{"id": "UC_OTHER", "snippet": {"title": "Other"}}]
        }
        with mock.patch.object(upload_video, "service", return_value=yt):
            with self.assertRaisesRegex(RuntimeError, "UC_LOCAL"):
                upload_video.schedule_video("TtA1aMXxEIM", "2030-01-02 21:30", "UC_LOCAL")
        yt.videos.return_value.update.assert_not_called()

    def test_main_schedule_passes_video_id_jst_time_and_channel(self):
        with mock.patch.object(upload_video, "schedule_video", return_value="x") as sched:
            code = upload_video.main(["schedule", "TtA1aMXxEIM", "2030-01-02 21:30"])
        self.assertEqual(code, 0)
        self.assertEqual(sched.call_args.args, ("TtA1aMXxEIM", "2030-01-02 21:30", "UC_LOCAL"))

    def test_wrong_channel_is_refused(self):
        yt = mock.Mock()
        yt.channels.return_value.list.return_value.execute.return_value = {
            "items": [{"id": "UC_OTHER", "snippet": {"title": "Other channel"}}]
        }
        with self.assertRaisesRegex(RuntimeError, "UC_LOCAL"):
            upload_video.assert_channel(yt, "UC_LOCAL")


if __name__ == "__main__":
    unittest.main()
