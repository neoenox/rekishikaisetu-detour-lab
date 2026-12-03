"""Unit tests for the standard Short build pipeline (short_build.py)."""
import json
import struct
import sys
import tempfile
import unittest
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import short_build as sb  # noqa: E402


def _tone_wav(path, seconds=0.1, rate=24000):
    """Write a tiny valid PCM16 mono wav."""
    frames = b"".join(
        struct.pack("<h", int(8000 * ((i % 40) / 40.0 - 0.5)))
        for i in range(int(rate * seconds))
    )
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(frames)
    return path


class StampTest(unittest.TestCase):
    def test_stamp_format(self):
        self.assertEqual(sb.stamp(0), "00:00:00,000")
        self.assertEqual(sb.stamp(3661.5), "01:01:01,500")
        self.assertEqual(sb.stamp(59.999), "00:00:59,999")


class TimingTest(unittest.TestCase):
    def test_scene_lengths(self):
        self.assertEqual(sb.scene_lengths([0.0, 2.5, 4.0], 6.0), [2.5, 1.5, 2.0])

    def test_check_lengths_accepts_3_to_9(self):
        sb.check_lengths([3.0, 9.0])
        with self.assertRaises(RuntimeError):
            sb.check_lengths([2.9])
        with self.assertRaises(RuntimeError):
            sb.check_lengths([9.1])

    def test_check_duration_bounds(self):
        sb.check_duration(30.0)
        sb.check_duration(45.0)
        with self.assertRaises(RuntimeError):
            sb.check_duration(29.9)
        with self.assertRaises(RuntimeError):
            sb.check_duration(45.1)
        # Recorded 25-28 s Ask Studio test exception.
        sb.check_duration(26.5, 25.0, 28.0)

    def test_word_count(self):
        self.assertEqual(sb.word_count([{"narr": "one two three"}]), 3)


class JoinWavsTest(unittest.TestCase):
    def test_join_wavs_gap_tail_and_starts(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            w1 = _tone_wav(td / "a.wav", 0.10)
            w2 = _tone_wav(td / "b.wav", 0.20)
            out = td / "joined.wav"
            starts, duration = sb.join_wavs([w1, w2], out, gap=0.2, tail=1.0)
            self.assertAlmostEqual(starts[0], 0.0, places=3)
            self.assertAlmostEqual(starts[1], 0.3, places=3)  # 0.1 + 0.2 gap
            self.assertAlmostEqual(duration, 1.5, places=1)   # 0.1+0.2gap+0.2+1.0 tail
            with wave.open(str(out), "rb") as w:
                self.assertEqual(w.getframerate(), 24000)
                self.assertEqual(w.getnchannels(), 1)


class SrtTest(unittest.TestCase):
    def test_write_srt_uses_audio_timing(self):
        with tempfile.TemporaryDirectory() as td:
            scenes = [{"narr": "First line."}, {"narr": "Second line."}]
            out = Path(td) / "x.srt"
            sb.write_srt(scenes, [0.0, 2.0], 4.0, out)
            text = out.read_text(encoding="utf8")
            self.assertIn("00:00:00,000 --> 00:00:01,900", text)
            self.assertIn("00:00:02,000 --> 00:00:03,900", text)
            self.assertIn("First line.", text)
            self.assertIn("Second line.", text)


class NarrationOutputsTest(unittest.TestCase):
    def test_make_narration_names_and_json(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            scenes = [{"narr": "a"}, {"narr": "b"}]
            # Pre-place wavs so no TTS model is needed (reuse=True path).
            for i in range(1, 3):
                _tone_wav(td / f"demo_scene{i}.wav", 0.05)
            audio, starts, duration = sb.make_narration(
                scenes, "demo", out_dir=td, speed=0.9, reuse=True)
            self.assertEqual(audio.name, "demo_narration.wav")
            meta = json.loads((td / "demo_scene_starts.json").read_text(encoding="utf8"))
            self.assertEqual(meta["scene_starts"], starts)
            self.assertAlmostEqual(meta["audio_duration"], duration, places=3)
            self.assertEqual(len(starts), 2)


class ApiSurfaceTest(unittest.TestCase):
    """The standard pipeline must keep this surface; episode scripts depend on it."""

    REQUIRED = [
        "font", "fit_text", "arrow", "overlay_base", "draw_scene_overlay",
        "wav_duration", "synth_scene", "join_wavs", "make_narration",
        "stamp", "write_srt", "scene_lengths", "check_lengths",
        "check_duration", "word_count", "check_background_gate",
        "render_scene", "write_concat_list", "mux_final", "report_audio",
        "ffmpeg", "W", "H", "FPS", "BGM_PATH", "VOICE_NAME",
    ]

    def test_api_surface(self):
        for name in self.REQUIRED:
            self.assertTrue(hasattr(sb, name), f"short_build.{name} missing")


if __name__ == "__main__":
    unittest.main()
