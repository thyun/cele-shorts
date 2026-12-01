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
    """Pixel positions measured on the hand-adjusted CapCut project (2026-12-01)."""

    def test_capcut_values(self):
        self.assertEqual((layout.TITLE_CC["size"], layout.CAPTION_CC["size"], layout.SOURCE_CC["size"]),
                         (13.0, 11.0, 7.0))
        self.assertEqual(layout.TITLE_SIZE, 84)

    def test_title_lines_match_capcut(self):
        short = SHORT | {"title": "윤아가 하루 한 번\n꼭 하려는 마스크팩", "title_highlights": ["마스크팩"], "source": "W KOREA"}
        with tempfile.TemporaryDirectory() as directory:
            build = load_build(Path(directory))
            path = Path(directory) / "title.png"
            build.title_png(path, short)
            rows = ink_rows(Image.open(path))
        for (top, bottom), (want_top, want_bottom) in zip(rows, [(186, 271), (285, 370)]):
            self.assertLessEqual(abs(top - want_top), 3)
            self.assertLessEqual(abs(bottom - want_bottom), 3)

    def test_caption_and_source_centres(self):
        with tempfile.TemporaryDirectory() as directory:
            build = load_build(Path(directory))
            band = build.caption_band(SHORT, 0, 4, 1.0)
            top, bottom = ink_rows(band)[0]
            self.assertLessEqual(abs(build.CAPTION_BAND_TOP + (top + bottom) / 2 - 1410), 5)
            path = Path(directory) / "source.png"
            build.text_png(path, "출처: W KOREA", layout.SOURCE_SIZE, layout.SOURCE_Y,
                           (255, 255, 255, 255), layout.SOURCE_STROKE, center=True)
            top, bottom = ink_rows(Image.open(path))[0]
            self.assertLessEqual(abs((top + bottom) / 2 - 1568), 5)

    def test_long_caption_shrinks_in_both_outputs(self):
        text = "저는 이게 위아래로 떨어져 있어가지고"
        px = layout.fit_size(text, layout.CAPTION_SIZE, layout.CAPTION_MAX_WIDTH)
        self.assertLess(px, layout.CAPTION_SIZE)
        self.assertLess(layout.capcut_size(layout.CAPTION_CC, px, layout.CAPTION_SIZE), 11.0)

    def test_disclosure_left_of_source(self):
        self.assertEqual(layout.disclosure(SHORT), "수수료 지급")
        self.assertEqual(layout.disclosure(SHORT | {"disclosure": ""}), "")
        with self.assertRaises(ValueError):
            layout.disclosure(SHORT | {"disclosure": "두\n줄"})
        with tempfile.TemporaryDirectory() as directory:
            build = load_build(Path(directory))
            path = Path(directory) / "disclosure.png"
            build.left_text_png(path, "수수료 지급", layout.SOURCE_SIZE, layout.DISCLOSURE_LEFT,
                                layout.SOURCE_Y, layout.SOURCE_STROKE)
            image = Image.open(path)
            left, top, right, bottom = image.getbbox()
        self.assertLessEqual(abs(left - layout.DISCLOSURE_LEFT), 2)
        self.assertLessEqual(abs((top + bottom) / 2 - 1568), 5)
        self.assertLess(right, 380)  # clear of the centred source text
        x = layout.disclosure_transform_x("수수료 지급")
        self.assertAlmostEqual((x + 1) * 540 - (right - left) / 2, layout.DISCLOSURE_LEFT, delta=6)


if __name__ == "__main__":
    unittest.main()
