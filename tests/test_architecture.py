"""Architecture ratchet: pipeline concepts must come from shorts_pipeline.

A ``build_*.py`` episode script keeps only episode data (SCENES, prompts,
draw_* functions, background assets). Narration, chrome, timing, concat and
audio-mix helpers are defined once in ``shorts_pipeline.py``; a build script
that re-defines them locally is a regression and fails this test.

``OFFENDERS`` is the migration baseline: it may only shrink. When a script is
migrated, remove it from the set; the test fails if the set lists a file that
no longer offends, forcing the list to stay honest.
"""
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PIPELINE_NAMES = {
    "font", "fit_text", "arrow", "draw_chrome", "chrome_png",
    "synth_scene", "trim_leading_silence", "fit_to_frames", "wav_duration",
    "make_audio", "assemble_audio", "stamp", "srt_text", "make_srt",
    "scene_lengths", "check_scene_lengths", "check_duration",
    "write_concat_list", "audio_mix_filter", "ensure_ytkit", "kokoro",
    "ffmpeg", "overlay_base", "scene_overlay_png", "word_count",
    "report_audio", "check_background_gate", "render_scene", "mux_final",
}

# Documented non-adopted drafts kept as evidence (SPEC.md §5, README):
# ocean-blue lineage and the superseded storm-cloud v1. They are frozen and
# exempt forever; do not migrate or delete them.
LEGACY_DRAFTS = {
    "build_fv.py",
    "build_short.py",
    "build_short_kokoro.py",
    "build_short_kokoro_high.py",
    "build_short_piper.py",
}

# Migration baseline captured 2026-12-03. Shrink-only.
OFFENDERS = {
    "build_blood_moon.py",
    "build_cloud_float.py",
    "build_clouds.py",
    "build_deepsea.py",
    "build_glass.py",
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
    "build_soap_bubble_colors.py",
    "build_sound_in_water.py",
    "build_star_twinkle.py",
    "build_stars.py",
    "build_storm_cloud_v2.py",
    "build_straw.py",
    "build_sunset.py",
    "build_violet.py",
}


def _pipeline_defs(path):
    tree = ast.parse(path.read_text(encoding="utf8"))
    return {n.name for n in tree.body
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))} & PIPELINE_NAMES


def _actual_offenders():
    offenders = {}
    for path in sorted(ROOT.glob("build_*.py")):
        if path.name in LEGACY_DRAFTS:
            continue
        defs = _pipeline_defs(path)
        if defs:
            offenders[path.name] = defs
    return offenders


def test_no_new_pipeline_reimplementations():
    offenders = _actual_offenders()
    new = set(offenders) - OFFENDERS
    assert not new, (
        "these build scripts define pipeline helpers locally; import them "
        f"from shorts_pipeline instead: {sorted(new)}")


def test_offender_baseline_only_shrinks():
    offenders = _actual_offenders()
    stale = OFFENDERS - set(offenders)
    assert not stale, (
        "these files no longer define pipeline helpers; remove them from "
        f"OFFENDERS in this test: {sorted(stale)}")


def test_legacy_drafts_still_exist():
    missing = LEGACY_DRAFTS - {p.name for p in ROOT.glob("build_*.py")}
    assert not missing, f"legacy draft scripts were deleted: {sorted(missing)}"
