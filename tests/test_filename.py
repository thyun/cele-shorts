import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "shorts"))
from filename import check_upload_title, output_name


class FilenameTest(unittest.TestCase):
    def test_upload_title_becomes_the_file_name(self):
        title = "류현진 유니폼 사러 나온 찐팬이 눈앞의 류현진을 못 알아봤다"
        self.assertEqual(output_name({"id": "s1", "upload_title": unicodedata.normalize("NFD", title)}), title)
        self.assertEqual(output_name({"id": "s1", "upload_title": " 1/2 가격:  대박. "}), "1／2 가격： 대박")

    def test_id_is_used_without_a_usable_title(self):
        for short in ({"id": "s1"}, {"id": "s1", "upload_title": None}, {"id": "s1", "upload_title": "..."}):
            self.assertEqual(output_name(short), "s1")

    def test_longest_youtube_title_fits_the_file_system(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / f"{output_name({'id': 's1', 'upload_title': '가' * 100})}.mp4").touch()

    def test_rejects_unusable_titles(self):
        for title in ("", "두 줄\n제목", 3):
            with self.assertRaises(ValueError):
                check_upload_title({"id": "s1", "upload_title": title})


if __name__ == "__main__":
    unittest.main()
