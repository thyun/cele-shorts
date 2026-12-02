import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shorts"))
from narration import narration_clips


class NarrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name)
        (self.work / "clip.mp4").touch()
        self.probe = {
            "format": {"duration": "2.5"},
            "streams": [
                {"codec_type": "video", "width": 1080, "height": 1920},
                {"codec_type": "audio"},
            ],
        }

    def clips(self, short):
        with patch("narration.subprocess.run") as run:
            run.return_value.stdout = json.dumps(self.probe)
            return narration_clips(short, self.work)

    def test_positions_are_independent(self):
        item = {"video": "clip.mp4", "text": "자막"}
        self.assertEqual(self.clips({"id": "test"}), {})
        for positions in (("intro",), ("outro",), ("intro", "outro")):
            short = {"id": "test", **{f"narration_{p}": item for p in positions}}
            clips = self.clips(short)
            self.assertEqual(set(clips), set(positions))
            self.assertTrue(all(clip["duration"] == 2.5 for clip in clips.values()))

    def test_invalid_input_is_rejected(self):
        for item in ({"video": "../outside.mp4", "text": "자막"},
                     {"video": "clip.mp4", "text": "  "}, None):
            with self.subTest(item=item), self.assertRaises(ValueError):
                self.clips({"id": "test", "narration_intro": item})

    def test_duration_dimensions_and_audio_are_required(self):
        for field in ("short", "long", "dimensions", "audio"):
            with self.subTest(field=field):
                original = json.loads(json.dumps(self.probe))
                if field == "short":
                    self.probe["format"]["duration"] = "1.9"
                elif field == "long":
                    self.probe["format"]["duration"] = "4.1"
                elif field == "dimensions":
                    self.probe["streams"][0]["width"] = 720
                else:
                    self.probe["streams"].pop()
                with self.assertRaises(ValueError):
                    self.clips({"id": "test", "narration_outro": {
                        "video": "clip.mp4", "text": "자막",
                    }})
                self.probe = original


if __name__ == "__main__":
    unittest.main()


from narration import narration_cues, volume_pieces


class NarrationCueTests(unittest.TestCase):
    def short(self, cues):
        return {"id": "t", "segments": [[10.0, 20.0, 0.5], [30.0, 40.0, 0.5]],
                "captions": [[12.0, 14.0, "대사"], [30.5, 39.0, "다른 대사"]],
                "narration_cues": cues}

    def test_defaults_and_order(self):
        cues = narration_cues(self.short([{"start": 10.2, "end": 11.8, "text": " 궁금하죠? "}]))
        self.assertEqual(cues, [{"start": 10.2, "end": 11.8, "text": "궁금하죠?", "volume": 0.25}])
        self.assertEqual(narration_cues({"id": "t", "segments": [], "captions": []}), [])

    def test_rejects_bad_cues(self):
        bad = [
            {"start": 12.5, "end": 13.0, "text": "대사와 겹침"},
            {"start": 19.0, "end": 31.0, "text": "구간을 넘김"},
            {"start": 15.0, "end": 16.0, "text": ""},
            {"start": 15.0, "end": 16.0, "text": "두\n줄"},
            {"start": 15.0, "end": 16.0, "text": "볼륨", "volume": 1.5},
            {"start": 16.0, "end": 15.0, "text": "역순"},
            {"start": 15.0, "end": 16.0, "text": "키", "speed": 1},
        ]
        for cue in bad:
            with self.subTest(cue=cue), self.assertRaises(ValueError):
                narration_cues(self.short([cue]))
        with self.assertRaises(ValueError):
            narration_cues(self.short([{"start": 15.0, "end": 17.0, "text": "a"},
                                       {"start": 16.0, "end": 18.0, "text": "b"}]))

    def test_volume_pieces_split_only_inside_segment(self):
        cues = [{"start": 15.0, "end": 16.0, "text": "a", "volume": 0.2}]
        self.assertEqual(volume_pieces(10.0, 20.0, cues),
                         [(10.0, 15.0, 1.0), (15.0, 16.0, 0.2), (16.0, 20.0, 1.0)])
        self.assertEqual(volume_pieces(30.0, 40.0, cues), [(30.0, 40.0, 1.0)])
        edge = [{"start": 10.0, "end": 11.0, "text": "a", "volume": 0.3}]
        self.assertEqual(volume_pieces(10.0, 20.0, edge), [(10.0, 11.0, 0.3), (11.0, 20.0, 1.0)])
