import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "shorts"))
sys.path.insert(0, str(ROOT / "tests"))
import layout
from test_captions import SHORT, load_build


def ink_rows(image):
    rows = np.where((np.asarray(image)[..., 3] > 0).any(axis=1))[0]
    groups, start = [], rows[0]
    for a, b in zip(rows, rows[1:]):
        if b != a + 1:
            groups.append((start, a))
            start = b
    return groups + [(start, rows[-1])]


class CapCutLayoutTests(unittest.TestCase):
    """Pixel positions measured on CapCut's own cover of the hand-adjusted
    project 2026-12-02-whoo-cream-v2-s1_shoot_day-mac98 (title, disclosure) and
    2026-12-01-yoona-mask-v3-s1_mask_daily-mac98 (source)."""

    def test_capcut_values(self):
        self.assertEqual((layout.TITLE_CC["size"], layout.CAPTION_CC["size"], layout.SOURCE_CC["size"],
                          layout.DISCLOSURE_CC["size"]), (18.0, 14.0, 7.0, 6.0))
        self.assertEqual((layout.TITLE_SIZE, layout.CAPTION_SIZE), (95, 74))
        self.assertTrue(Path(layout.TEXT_FONT).is_file())

    def test_title_lines_match_capcut(self):
        short = SHORT | {"title": "김지원 중요한 촬영일수록\n꼭 쓴다는 이유",
                         "title_highlights": ["꼭 쓴다는 이유"], "source": "Marie Claire Korea"}
        with tempfile.TemporaryDirectory() as directory:
            build = load_build(Path(directory))
            path = Path(directory) / "title.png"
            build.title_png(path, short)
            image = Image.open(path)
            rows = ink_rows(image)
            alpha = np.asarray(image)[..., 3] > 0
        self.assertEqual(len(rows), 2)
        for (top, bottom), (want_top, want_bottom), (want_left, want_right) in zip(
                rows, [(159, 258), (292, 389)], [(46, 1035), (259, 818)]):
            self.assertLessEqual(abs(top - want_top), 3)
            self.assertLessEqual(abs(bottom - want_bottom), 3)
            cols = np.where(alpha[top:bottom + 1].any(axis=0))[0]
            self.assertLessEqual(abs(cols[0] - want_left), 6)
            self.assertLessEqual(abs(cols[-1] - want_right), 6)
        # CapCut italic_degree 10 is drawn as a 10° lean.
        self.assertAlmostEqual(layout.TITLE_ITALIC, 0.1763, places=3)

    def test_caption_and_source_centres(self):
        with tempfile.TemporaryDirectory() as directory:
            build = load_build(Path(directory))
            band = build.caption_band(SHORT, 0, 4, 1.0)
            top, bottom = ink_rows(band)[0]
            # Same anchor rule as the title font: ink about 5px above CapCut's centre (1410).
            self.assertLessEqual(abs(build.CAPTION_BAND_TOP + (top + bottom) / 2 - 1405), 5)
            path = Path(directory) / "source.png"
            build.text_png(path, "출처: W KOREA", layout.SOURCE_SIZE, layout.SOURCE_Y,
                           (255, 255, 255, 255), layout.SOURCE_STROKE, center=True,
                           face=layout.ui_font)
            top, bottom = ink_rows(Image.open(path))[0]
            self.assertLessEqual(abs((top + bottom) / 2 - 1568), 5)

    def test_long_caption_shrinks_in_both_outputs(self):
        text = "저는 이게 위아래로 떨어져 있어가지고"
        px = layout.fit_size(text, layout.CAPTION_SIZE, layout.CAPTION_MAX_WIDTH)
        self.assertLess(px, layout.CAPTION_SIZE)
        self.assertLess(layout.capcut_size(layout.CAPTION_CC, px, layout.CAPTION_SIZE), 14.0)

    def test_disclosure_left_of_source(self):
        self.assertEqual(layout.disclosure(SHORT), "")
        self.assertEqual(layout.disclosure(SHORT | {"disclosure": "수수료 지급"}), "수수료 지급")
        with self.assertRaises(ValueError):
            layout.disclosure(SHORT | {"disclosure": "두\n줄"})
        with tempfile.TemporaryDirectory() as directory:
            build = load_build(Path(directory))
            path = Path(directory) / "disclosure.png"
            build.left_text_png(path, "수수료 지급", layout.DISCLOSURE_SIZE, layout.DISCLOSURE_LEFT,
                                layout.SOURCE_Y, layout.SOURCE_STROKE)
            image = Image.open(path)
            left, top, right, bottom = image.getbbox()
        self.assertLessEqual(abs(left - layout.DISCLOSURE_LEFT), 2)
        self.assertLessEqual(abs((top + bottom) / 2 - 1568), 5)
        self.assertLessEqual(abs(right - 225), 8)  # CapCut cover: ink 42..225
        self.assertLess(right, 280)  # clear of the centred source text
        x = layout.disclosure_transform_x("수수료 지급")
        self.assertAlmostEqual((x + 1) * 540 - (right - left) / 2, layout.DISCLOSURE_LEFT, delta=6)
        self.assertAlmostEqual(x, -0.7519, delta=0.015)  # value saved by CapCut


if __name__ == "__main__":
    unittest.main()
