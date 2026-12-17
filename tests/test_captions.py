import importlib.util
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "shorts"))
import captions
from cli import validate_visual_options

SHORT = {
    "id": "test",
    "layout": "center",
    "segments": [[10, 15, 0.5]],
    "captions": [[10, 12, "립밤 중 세계 최고"], [12.01, 14, "이게 진짜"]],
    "highlight_color": [0.0, 1.0, 0.0],
}


def load_build(root):
    plan = root / "plan.json"
    plan.write_text(json.dumps({"shorts": []}), encoding="utf-8")
    env = {
        "SHORTS_PLAN": str(plan), "SHORTS_SOURCE": str(root / "source.mp4"),
        "SHORTS_OUTPUT": str(root / "output"), "SHORTS_PNG": str(root / "renders"),
        "SHORTS_WORK": str(root / "work"),
    }
    spec = importlib.util.spec_from_file_location("shorts_build_caption_test", ROOT / "shorts" / "build.py")
    module = importlib.util.module_from_spec(spec)
    with patch.dict(os.environ, env):
        spec.loader.exec_module(module)
    return module


class CaptionStyleTests(unittest.TestCase):
    def test_plain_plan_is_unchanged(self):
        validate_visual_options(SHORT)
        self.assertFalse(captions.styled(SHORT))

    def test_valid_styles(self):
        short = SHORT | {
            "caption_animation": "pop",
            "caption_styles": [
                {"color": [1, 1, 0.6], "highlights": ["최고"], "word_times": [10, 10.5, 10.9, 11.4]},
                {},
            ],
        }
        validate_visual_options(short)
        self.assertTrue(captions.animated(short))
        base, spans = captions.caption_colors(short, 0)
        self.assertEqual(base, (1, 1, 0.6))
        self.assertEqual(spans, [(8, 10, (0.0, 1.0, 0.0))])

    def test_invalid_styles(self):
        bad = [
            {"caption_animation": "bounce"},
            {"caption_styles": [{}]},
            {"caption_styles": [{"font": "x"}, {}]},
            {"caption_styles": [{"color": [2, 0, 0]}, {}]},
            {"caption_styles": [{"highlights": ["없는말"]}, {}]},
            {"caption_styles": [{"word_times": [10, 11]}, {}]},
            {"caption_styles": [{"word_times": [10, 11, 10.5, 11.5]}, {}]},
            {"caption_styles": [{"word_times": [9, 10, 11, 11.5]}, {}]},
        ]
        for extra in bad:
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                validate_visual_options(SHORT | extra)

    def test_estimated_word_times_follow_character_counts(self):
        self.assertEqual(captions.estimate_word_times(0, 6, "가나 다 라마바"), [0, 2, 3])
        self.assertEqual(captions.word_spans("이게  진짜!"), [(0, 2), (4, 7)])

    def test_pop_scale_settles(self):
        self.assertAlmostEqual(captions.pop_scale(0), captions.POP_SCALE)
        self.assertLess(captions.pop_scale(captions.POP_SECONDS / 2), captions.POP_SCALE)
        self.assertEqual(captions.pop_scale(captions.POP_SECONDS), 1.0)

    def test_band_reveals_words_and_colours_highlight(self):
        short = SHORT | {"caption_styles": [{"highlights": ["최고"]}, {}]}
        with tempfile.TemporaryDirectory() as directory:
            build = load_build(Path(directory))
            one = build.caption_band(short, 0, 1, 1.0)
            full = build.caption_band(short, 0, 4, 1.0)
            popped = build.caption_band(short, 0, 4, captions.POP_SCALE)
        self.assertLess(one.getbbox()[2], full.getbbox()[2])
        self.assertIn((0, 255, 0, 255), full.getdata())
        self.assertGreater(popped.getbbox()[2] - popped.getbbox()[0],
                           full.getbbox()[2] - full.getbbox()[0])

    def test_words_keep_final_positions_while_revealed(self):
        with tempfile.TemporaryDirectory() as directory:
            build = load_build(Path(directory))
            first = build.caption_band(SHORT, 0, 1, 1.0).getbbox()
            full = build.caption_band(SHORT, 0, 4, 1.0).getbbox()
        self.assertEqual(first[0], full[0])
        self.assertLess(first[2], full[2])

    def test_caption_frames_link_cached_images(self):
        short = SHORT | {"caption_animation": "pop"}
        with tempfile.TemporaryDirectory() as directory:
            build = load_build(Path(directory))
            folder = Path(directory) / "frames"
            build.caption_frames(short, lambda t, after=-1: (t - 10) / 1.2, 5 / 1.2, folder)
            frames = sorted(folder.glob("[0-9]*.png"))
            self.assertEqual(len(frames), 125)
            self.assertLess(len(list(folder.glob("cache_*.png"))), len(frames))

    def test_static_captions_never_pop_in_mp4(self):
        for animation in ("typewriter", "none"):
            short = SHORT | {"caption_animation": animation}
            with tempfile.TemporaryDirectory() as directory:
                build = load_build(Path(directory))
                calls = []
                band = build.caption_band
                with patch.object(build, "caption_band",
                                  lambda s, k, visible, scale: calls.append(scale) or band(s, k, visible, scale)):
                    build.caption_frames(short, lambda t, after=-1: (t - 10) / 1.2, 5 / 1.2,
                                         Path(directory) / "frames")
            self.assertTrue(calls)
            self.assertEqual(set(calls), {1.0}, animation)

    def test_typewriter_is_left_to_capcut(self):
        short = SHORT | {"caption_animation": "typewriter",
                         "caption_styles": [{"word_times": [10, 10.5, 11, 11.6]}, {}]}
        validate_visual_options(short)
        self.assertTrue(captions.typewriter(short))
        self.assertFalse(captions.animated(short))  # MP4 shows captions whole and still
        # "립밤 중 세계 최고": last word starts at character 8 of 10, spoken at 11.6s.
        seconds = captions.typewriter_seconds(short, 0, 0.0, 2.0, lambda t, after=-1: t - 10)
        self.assertAlmostEqual(seconds, 1.6 * 10 / 8 if 1.6 * 10 / 8 <= 2.0 else 2.0)
        self.assertLessEqual(seconds, 2.0)

    def test_typewriter_reveal_never_outlasts_caption(self):
        short = SHORT | {"caption_animation": "typewriter"}
        seconds = captions.typewriter_seconds(short, 1, 0.0, 0.1, lambda t, after=-1: (t - 12.01) / 20)
        self.assertLessEqual(seconds, 0.1)
        self.assertGreater(seconds, 0)


class RepeatedSourceRangeTests(unittest.TestCase):
    def test_repeated_line_maps_to_later_segment_in_order(self):
        # Hook reuses 20-22s, which is played again at the end of segment 2 (15-22s).
        segs, speed = [[20, 22, 0.5], [15, 22, 0.5]], 1.0
        offs = [0.0, 2.0]

        def to_out(t, after=-1.0):
            for (a, b, _), o in zip(segs, offs):
                if a <= t <= b and o + (t - a) / speed >= after:
                    return o + (t - a) / speed
            raise ValueError(t)

        short = {"captions": [[20, 22, "훅"], [15, 19, "중간"], [20, 22, "훅"]]}
        with tempfile.TemporaryDirectory() as directory:
            build = load_build(Path(directory))
            self.assertEqual(build.caption_windows(short, to_out),
                             [(0.0, 2.0), (2.0, 6.0), (7.0, 9.0)])


if __name__ == "__main__":
    unittest.main()
