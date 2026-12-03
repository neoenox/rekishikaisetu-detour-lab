"""Tests for the canonical Shorts pipeline (shorts_pipeline.py).

Pure/PIL/wave-level only: Kokoro synthesis and ffmpeg runs are not exercised
here. Run with::

    PYTHONPATH=E:\\yt-shorts-kit python -m pytest tests/ -q
"""
import json
import wave
from array import array
from pathlib import Path

import pytest

import shorts_pipeline as sp


def _write_wav(path, rate=24000, seconds=1.0, amp=1000, lead_silence=0.0):
    n = int(rate * seconds)
    lead = int(rate * lead_silence)
    samples = array("h", [0] * lead + [amp] * (n - lead))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(samples.tobytes())


def test_stamp_format():
    assert sp.stamp(0) == "00:00:00,000"
    assert sp.stamp(3661.5) == "01:01:01,500"
    assert sp.stamp(65.25) == "00:01:05,250"


def test_srt_text_uses_scene_narration_and_ends_before_next_start():
    scenes = [{"narr": "First line."}, {"narr": "Second line."}]
    starts = [0.0, 4.0]
    duration = 9.0
    text = sp.srt_text(scenes, starts, duration)
    lines = text.splitlines()
    assert lines[0] == "1"
    assert lines[1] == "00:00:00,000 --> 00:00:03,900"
    assert lines[2] == "First line."
    assert lines[5] == "00:00:04,000 --> 00:00:08,900"
    assert lines[6] == "Second line."


def test_scene_lengths_and_validation():
    starts = [0.0, 4.0, 9.0]
    duration = 15.0
    assert sp.scene_lengths(starts, duration) == [4.0, 5.0, 6.0]
    assert sp.check_scene_lengths(starts, duration) == [4.0, 5.0, 6.0]
    with pytest.raises(RuntimeError, match="scene 2"):
        sp.check_scene_lengths([0.0, 4.0, 13.5], 20.0, min_s=3.0, max_s=9.0)


def test_check_duration_bounds():
    sp.check_duration(35.0)
    with pytest.raises(RuntimeError, match="outside"):
        sp.check_duration(20.0)


def test_write_concat_list(tmp_path):
    p = tmp_path / "list.txt"
    sp.write_concat_list([("a.png", 3.5), ("b.png", None)], p)
    assert p.read_text(encoding="utf8") == \
        "file 'a.png'\nduration 3.500\nfile 'b.png'\n"


def test_audio_mix_filter_canonical():
    f = sp.audio_mix_filter()
    assert "volume=0.06" in f
    assert "loudnorm=I=-14:TP=-1.5:LRA=11" in f
    assert "alimiter=limit=0.7" in f
    assert "amix=inputs=2:duration=first" in f
    assert sp.audio_mix_filter(bgm_volume=0.1).startswith("[1:a]volume=1.0")


def test_trim_leading_silence(tmp_path):
    wav = tmp_path / "s.wav"
    _write_wav(wav, lead_silence=0.5, seconds=1.0)
    rate = sp.trim_leading_silence(wav)
    with wave.open(str(wav), "rb") as w:
        remaining = w.getnframes() / rate
    assert remaining == pytest.approx(0.5, abs=0.02)


def test_fit_to_frames():
    samples = array("h", [1, 2, 3])
    assert list(sp.fit_to_frames(samples, 1, 5)) == [1, 2, 3, 0, 0]
    assert list(sp.fit_to_frames(samples, 1, 2)) == [1, 2]


def test_assemble_audio_gap_tail_and_starts(tmp_path):
    rate = 24000
    wavs = []
    for i, sec in enumerate((1.0, 0.5), 1):
        p = tmp_path / f"scene{i}.wav"
        _write_wav(p, rate=rate, seconds=sec)
        wavs.append(p)
    audio, starts, duration = sp.assemble_audio(wavs, "demo", out_dir=tmp_path,
                                             gap=0.2, tail=1.0)
    assert starts == pytest.approx([0.0, 1.2])
    # duration = 1.0 + 0.5 + gap(0.2) + tail(1.0)
    assert duration == pytest.approx(2.7, abs=0.01)
    assert audio.name == "demo_narration.wav"
    data = json.loads((tmp_path / "demo_scene_starts.json").read_text())
    assert data["scene_starts"] == pytest.approx([0.0, 1.2])
    assert data["audio_duration"] == pytest.approx(duration, abs=0.01)
    with wave.open(str(audio), "rb") as w:
        assert w.getframerate() == rate
        assert w.getnframes() / rate == pytest.approx(duration, abs=0.01)


def test_font_and_chrome_render(tmp_path):
    font_path = Path(sp.FONT_FILE)
    if not font_path.exists():
        pytest.skip("NotoSansJP-VF.ttf not installed")
    img = sp.Image.new("RGBA", (sp.W, sp.H), (10, 20, 40, 255))
    d = sp.ImageDraw.Draw(img, "RGBA")
    sp.draw_chrome(d, "Big", "sub", "src", ["cap one", "cap two"])
    sp.draw_chrome(d, "Big2", "sub2", "src2", ["cap"], panel="lower")
    png = tmp_path / "chrome.png"
    sp.chrome_png("Big", "sub", "src", ["cap"], png)
    assert png.stat().st_size > 0
