"""Architecture guard: every build_*.py is classified and follows its class rules.

ACTIVE scripts are the standard pipeline: they must build on ``short_build``
and must not re-implement pipeline helpers (fonts, audio, SRT, mux, scenes).
LEGACY scripts are frozen records of already-uploaded episodes or superseded
drafts; they stay in place for the VIDEO_*.md records but must be listed here
and documented in IMPLEMENTATION_MAP.md so nobody mistakes them for the
standard. See ENTROPY_ADR.md ADR-002.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAP = ROOT / "IMPLEMENTATION_MAP.md"

ACTIVE = {
    "build_dew_point.py",
    "build_rainbow.py",
    "build_storm_cloud.py",
}

LEGACY = {
    "build_blood_moon.py",
    "build_cloud_float.py",
    "build_clouds.py",
    "build_dark_sky.py",
    "build_deepsea.py",
    "build_fog_cloud.py",
    "build_fv.py",
    "build_glass.py",
    "build_hot_road_mirage.py",
    "build_ice_floats.py",
    "build_iceberg.py",
    "build_lightning_thunder.py",
    "build_mirror_flip.py",
    "build_moon.py",
    "build_moon_follow.py",
    "build_ninjasat_thermosphere.py",
    "build_polar_water.py",
    "build_rainbow_order.py",
    "build_red_sprite.py",
    "build_shadow_sharpness.py",
    "build_short.py",
    "build_short_kokoro.py",
    "build_short_kokoro_high.py",
    "build_short_piper.py",
    "build_soap_bubble_colors.py",
    "build_sound_in_water.py",
    "build_star_twinkle.py",
    "build_stars.py",
    "build_storm_cloud_v2.py",
    "build_straw.py",
    "build_sunset.py",
    "build_violet.py",
}

# Helpers that must live only in short_build.py.
BANNED_DEFS = [
    r"def\s+make_audio\b", r"def\s+make_srt\b", r"def\s+synth_scene\b",
    r"def\s+stamp\b", r"def\s+wav_duration\b", r"def\s+join_wavs\b",
    r"def\s+make_narration\b", r"def\s+write_srt\b", r"def\s+scene_lengths\b",
    r"def\s+check_lengths\b", r"def\s+check_duration\b", r"def\s+word_count\b",
    r"def\s+fit_text\b", r"def\s+font\b", r"def\s+overlay_base\b",
    r"def\s+draw_scene_overlay\b", r"def\s+draw_scene_image\b",
    r"def\s+make_overlay\b", r"def\s+render_scene\b",
    r"def\s+write_concat_list\b", r"def\s+mux_final\b",
    r"def\s+check_background_gate\b", r"def\s+ensure_scene_clips\b",
    r"def\s+arrow\b",
]
BANNED_LITERALS = [
    r"NotoSansJP-VF", r"amix=inputs=2", r"loudnorm=", r"alimiter=",
    r"kokoro_onnx", r"edge_tts", r"Kokoro\(", r"maou_bgm_piano12",
    r"volume=0\.\d+", r"I=-14",
]


def _build_scripts():
    return {p.name for p in ROOT.glob("build_*.py")}


class BuildScriptRegistryTest(unittest.TestCase):
    def test_every_build_script_is_classified(self):
        scripts = _build_scripts()
        classified = ACTIVE | LEGACY
        self.assertEqual(
            scripts - classified, set(),
            "unclassified build_*.py — add to ACTIVE (uses short_build) or "
            "LEGACY (frozen record) in tests/test_build_scripts.py")
        self.assertEqual(
            classified - scripts, set(),
            "registry lists files that no longer exist")
        self.assertFalse(ACTIVE & LEGACY)

    def test_active_scripts_use_short_build(self):
        for name in sorted(ACTIVE):
            src = (ROOT / name).read_text(encoding="utf8")
            self.assertIsNotNone(
                re.search(r"^\s*(import\s+short_build|from\s+short_build\s+import)",
                          src, re.M),
                f"{name}: ACTIVE build must import short_build")

    def test_active_scripts_do_not_reimplement_pipeline(self):
        for name in sorted(ACTIVE):
            src = (ROOT / name).read_text(encoding="utf8")
            for pat in BANNED_DEFS + BANNED_LITERALS:
                self.assertIsNone(
                    re.search(pat, src),
                    f"{name}: pipeline code belongs in short_build.py "
                    f"(matched {pat!r})")

    def test_legacy_scripts_are_documented(self):
        self.assertTrue(MAP.is_file(), "IMPLEMENTATION_MAP.md missing")
        doc = MAP.read_text(encoding="utf8")
        for name in sorted(LEGACY):
            self.assertIn(name, doc,
                          f"{name} is LEGACY but not documented in IMPLEMENTATION_MAP.md")


if __name__ == "__main__":
    unittest.main()
