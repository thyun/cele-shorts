import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "shorts"))
import publish

NOW = datetime(2026, 12, 23, 9, tzinfo=timezone(timedelta(hours=9)))
META = {"channel_id": publish.CHANNEL, "format": "story", "title": "제목", "file": "output/a.mp4",
        "description": "설명. 구매 시 수수료를 받을 수 있습니다.", "affiliate": True,
        "ai_disclosure": False, "ai_disclosure_reason": "실제 장면만 사용",
        "sources": [{"url": "https://example.com", "rights": "제조사 제공"}],
        "experiment": "정보형", "publish_at": "2026-12-23T18:00:00+09:00"}


class PublishTest(unittest.TestCase):
    def test_complete_metadata_passes(self):
        self.assertEqual(publish.problems(META, [], NOW), [])

    def test_each_mistake_blocks_the_upload(self):
        for change, text in (({"channel_id": "UCs53uru_onELnsF8EeMLMiQ"}, "Celeb Dj"),
                             ({"description": "고지 없음"}, "제휴"),
                             ({"ai_disclosure": None}, "ai_disclosure"),
                             ({"sources": []}, "sources"),
                             ({"publish_at": "2026-12-23T09:10:00+09:00"}, "30분"),
                             ({"publish_at": "2026-12-23T18:00:00"}, "시간대")):
            self.assertIn(text, " ".join(publish.problems({**META, **change}, [], NOW)))

    def test_daily_limit_and_duplicates(self):
        old = [{"file": f"output/{i}.mp4", "title": f"다른 {i}", "publish_at": META["publish_at"]} for i in range(2)]
        self.assertIn("이미 2편", publish.problems(META, old, NOW)[0])
        self.assertIn("이미 올린", publish.problems(META, [{**META, "publish_at": "2026-12-22T18:00:00+09:00"}], NOW)[0])

    def test_large_file_is_shrunk(self):
        with tempfile.TemporaryDirectory() as folder:
            video = Path(folder) / "a.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                            "nullsrc=s=1080x1920:r=30:d=8,geq=random(1)*255:128:128", "-f", "lavfi", "-i",
                            "sine=duration=8", "-c:v", "libx264", "-preset", "ultrafast", "-b:v", "20M",
                            str(video)], check=True)
            self.assertGreater(video.stat().st_size, publish.MAX_BYTES)
            copy = publish.upload_copy(video, 8, "가격: 1/2")
            self.assertEqual(copy, Path(folder) / "upload" / "가격： 1／2.mp4")
            self.assertLessEqual(copy.stat().st_size, publish.MAX_BYTES)


if __name__ == "__main__":
    unittest.main()
