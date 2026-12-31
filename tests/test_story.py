import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "shorts"))
import story


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], check=True)


def sample(work):
    for i, seconds in enumerate((1.3, 2.1, 1.7)):
        ffmpeg("-f", "lavfi", "-i", f"sine=frequency={300 + i * 100}:duration={seconds}", work / f"{i}.wav")
    ffmpeg("-f", "lavfi", "-i", "testsrc=size=640x360:rate=25:duration=4", work / "clip.mp4")
    ffmpeg("-f", "lavfi", "-i", "color=c=teal:size=800x800", "-frames:v", "1", work / "photo.png")
    media = ("clip.mp4", "photo.png", "clip.mp4")
    return {
        "id": "s1", "title": "다들 이 가격이라\n고장인 줄 알았던 물건", "title_highlights": ["고장인 줄"],
        "facts": [{"claim": "시험", "url": "https://example.com", "checked_on": "2026-12-22"}],
        "beats": [{"text": f"내레이션 자막이 이 자리에 나오는지 보는 시험용 문장 {i}번이에요", "audio": f"{i}.wav",
                   "media": m, "credit": "제조사", "rights": "시험"} for i, m in enumerate(media)],
    }


class StoryTest(unittest.TestCase):
    def test_render_matches_narration_length(self):
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder)
            target = story.render(sample(work), work, work / "out")
            self.assertAlmostEqual(story.duration(target), 1.3 + 2.1 + 1.7 + 3 * story.GAP, delta=0.1)
            size = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                                            "stream=width,height", "-of", "csv=p=0", str(target)], text=True)
            self.assertEqual(size.strip(), "1080,1920")
            self.assertEqual((work / "out" / "s1.srt").read_text().count("-->"), 3)

    def test_renders_silent_without_voice(self):
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder)
            plan = {**sample(work), "voice": False}
            for beat in plan["beats"]:
                del beat["audio"]
            with self.assertRaisesRegex(ValueError, "seconds"):
                story.validate(plan, work)
            for beat in plan["beats"]:
                beat["seconds"] = 1.5
            plan["upload_title"] = "다들 고장인 줄 알았던 물건, 가격이 100% 진짜였다"
            target = story.render(plan, work, work / "out")
            self.assertEqual(target.name, plan["upload_title"] + ".mp4")
            self.assertTrue(target.with_suffix(".srt").is_file())
            self.assertAlmostEqual(story.duration(target), 4.5, delta=0.1)
            kinds = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type",
                                             "-of", "csv=p=0", str(target)], text=True).split()
            self.assertEqual(sorted(kinds), ["audio", "video"])

    def test_rejects_unsourced_or_short_footage(self):
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder)
            plan = sample(work)
            with self.assertRaisesRegex(ValueError, "facts"):
                story.validate({**plan, "facts": []}, work)
            plan["beats"][0]["start"] = 3.5
            with self.assertRaisesRegex(ValueError, "짧습니다"):
                story.validate(plan, work)
            plan["beats"][0].update(start=0, media="../outside.mp4")
            with self.assertRaisesRegex(ValueError, "작업 폴더"):
                story.validate(plan, work)


if __name__ == "__main__":
    unittest.main()
