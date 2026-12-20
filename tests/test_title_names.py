import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shorts"))
from title_style import highlight_color, name_color, title_parts, title_ranges


def short(**extra):
    return {"id": "t", "title": "없으면 못 산다며\n사나가 꺼낸 것", "title_highlights": ["꺼낸 것"],
            "source": "채널"} | extra


class TitleNameTests(unittest.TestCase):
    def test_name_gets_its_own_colour(self):
        s = short(title_names=["사나"])
        accent, person = highlight_color(s), name_color(s)
        self.assertNotEqual(accent, person)
        self.assertEqual(title_parts(s)[1][1], [(0, 2, person), (4, 8, accent)])
        self.assertEqual(title_ranges(s), [(10, 12, person), (14, 18, accent)])

    def test_default_name_colour_is_far_from_any_highlight(self):
        for accent in ([1.0, 0.85, 0.2], [0.35, 0.92, 0.85], [1.0, 0.62, 0.72], [0.45, 0.9, 0.4]):
            s = short(title_names=["사나"], highlight_color=accent)
            distance = sum((a - b) ** 2 for a, b in zip(name_color(s), accent)) ** 0.5
            self.assertGreaterEqual(distance, 0.35, accent)

    def test_name_inside_a_highlight_keeps_the_name_colour(self):
        s = short(title_names=["사나"], title_highlights=["사나가 꺼낸 것"])
        accent, person = highlight_color(s), name_color(s)
        self.assertEqual(title_parts(s)[1][1], [(0, 2, person), (2, 8, accent)])

    def test_without_names_nothing_changes(self):
        self.assertEqual(title_parts(short())[1][1], [(4, 8, highlight_color(short()))])

    def test_invalid_names_and_colours_are_rejected(self):
        for bad in (short(title_names=["로제"]), short(title_names="사나"),
                    short(title_names=["사나"], name_color=[1.0, 0.88, 0.2]),
                    short(title_names=["사나"], name_color=[2, 0, 0])):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                title_parts(bad)


if __name__ == "__main__":
    unittest.main()
