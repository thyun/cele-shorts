import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "shorts"))
import silence
from inserts import area, check_licence, credits, inserts
from sources import GAP, label_windows, locate, resolve, restore


def video(path, color, seconds=4, size="128x72", rate=48000, layout="stereo"):
    subprocess.run([
        "ffmpeg", "-v", "error", "-n", "-f", "lavfi", "-i", f"color={color}:s={size}:r=30:d={seconds}",
        "-f", "lavfi", "-i", f"sine=440:r={rate}:d={seconds}", "-ac", "1" if layout == "mono" else "2",
        "-c:v", "libx264", "-c:a", "aac", "-shortest", str(path)], check=True)


def colour_at(path, t, x=540, y=900):
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-ss", str(t), "-i", str(path), "-frames:v", "1",
        "-vf", f"crop=2:2:{x}:{y},format=rgb24", "-f", "rawvideo", "-"])
    r, g, b = raw[:3]
    return max((r, "red"), (g, "green"), (b, "blue"))[1]


BASE = {"id": "s1", "layout": "center", "title": "First line\nSecond line", "title_highlights": ["First"],
        "source": "Main", "captions": []}


class SourceTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.work = Path(folder.name).resolve()
        (self.work / "b.mp4").write_bytes(b"x")
        self.extra = {"b": {"file": "b.mp4", "source": "Other", "source_url": "https://youtu.be/abcdefghijk"}}

    def plan(self, **short):
        return {"sources": self.extra, "shorts": [BASE | short]}

    def test_round_trip_covers_every_kind_of_time(self):
        plan = self.plan(
            segments=[[1, 2, 0.5], ["b:3.25", "b:6", 0.4], ["b:1234.567", "b:1240", 0.4]], captions=[["b:3.3", "b:4", "말"]],
            caption_styles=[{"word_times": ["b:3.3"]}], narration_cues=[{"start": "b:4.5", "end": "b:5", "text": "n"}],
            inserts=[{"start": "b:5", "end": "b:5.5"}])
        resolved = resolve(plan, self.work)
        short = resolved["shorts"][0]
        self.assertEqual(short["segments"][1][:2], [GAP + 3.25, GAP + 6])
        self.assertEqual(short["caption_styles"][0]["word_times"], [GAP + 3.3])
        entry, local = locate(resolved["_sources"], short["inserts"][0]["start"])
        self.assertEqual((entry["key"], local), ("b", 5.0))
        self.assertEqual(restore(resolved), plan)

    def test_plan_without_sources_is_unchanged(self):
        plan = {"shorts": [BASE | {"segments": [[1, 2.5, 0.5]]}]}
        self.assertEqual(restore(resolve(plan, self.work)), plan)

    def test_bad_times_and_sources_are_rejected(self):
        for segments in ([["c:1", "c:2", 0.5]], [["b:1", 2, 0.5]], [["b:x", "b:2", 0.5]], [["b-1", "b:2", 0.5]]):
            with self.subTest(segments=segments), self.assertRaises(ValueError):
                resolve(self.plan(segments=segments), self.work)
        for change in ({"file": "missing.mp4"}, {"file": "../b.mp4"}, {"source_url": ""}, {"volume": 9}, {"typo": 1}):
            self.extra = {"b": self.extra["b"] | change}
            with self.subTest(change=change), self.assertRaises(ValueError):
                resolve(self.plan(segments=[[1, 2, 0.5]]), self.work)

    def test_labels_follow_the_source_and_give_way_to_a_credit(self):
        resolved = resolve(self.plan(segments=[[1, 2, 0.5], [3, 4, 0.5], ["b:1", "b:3", 0.5]]), self.work)
        windows = [(0, 1), (1, 2), (2, 4)]
        self.assertEqual(label_windows(resolved["shorts"][0], resolved["_sources"], windows, [(2.5, 3, "사진가")]), [
            ("출처: Main", 0, 2), ("출처: Other", 2, 2.5), ("자료: 사진가", 2.5, 3), ("출처: Other", 3, 4)])

    def test_pauses_are_measured_in_the_right_file(self):
        resolved = resolve(self.plan(segments=[[1, 2, 0.5], ["b:3", "b:5", 0.5]]), self.work)
        calls = []

        def pauses(path, start, end):
            calls.append((Path(path).name, round(start, 3), round(end, 3)))
            return [(2.9, 2.95)] if Path(path).name == "b.mp4" and start < 3 else []
        with patch.object(silence, "detect_pauses", side_effect=pauses):
            snapped, _ = silence.snap_plan(resolved, self.work / "long.mp4")
        self.assertIn(("b.mp4", 2.5, 3.5), calls)
        self.assertIn(("long.mp4", 0.5, 1.5), calls)
        self.assertAlmostEqual(snapped["shorts"][0]["segments"][1][0], GAP + 2.91, places=3)


class InsertTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.work = Path(folder.name).resolve()
        Image.new("RGB", (400, 300), "green").save(self.work / "a.png")
        self.item = {"start": 1, "end": 2, "file": "a.png", "license": "CC BY 4.0", "credit": "Kim",
                     "title": "Size", "url": "https://example.org/a"}

    def check(self, *items):
        return inserts(BASE | {"segments": [[0, 3, 0.5], [5, 8, 0.5]], "inserts": list(items)}, self.work, 1.2)

    def test_only_allowed_licences(self):
        for text in ("CC0", "CC0 1.0", "Public Domain", "퍼블릭 도메인", "직접 제작", "무료 스톡: Pexels"):
            self.assertEqual(check_licence(text), "free")
        for text in ("CC BY", "CC BY 4.0", "cc-by 2.0"):
            self.assertEqual(check_licence(text), "by")
        for text in ("", None, "CC BY-SA 4.0", "CC BY-NC 4.0", "CC BY-ND 4.0", "미확인", "YouTube 표준"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                check_licence(text)

    def test_placement_and_required_fields(self):
        result = self.check(self.item)[0]
        self.assertEqual((result["segment"], result["video"]), (0, False))
        self.assertAlmostEqual(result["seconds"], 1 / 1.2)
        for change in ({"end": 5.5}, {"start": 2, "end": 2}, {"file": "none.png"}, {"file": "../a.png"},
                       {"credit": ""}, {"url": "http://x"}, {"license": "CC BY-SA 4.0"}, {"focus": [2, 0]},
                       {"fit": "stretch"}, {"typo": 1}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.check(self.item | change)
        with self.assertRaises(ValueError):
            self.check(self.item, self.item | {"start": 1.5, "end": 2.5})
        self.check(self.item | {"license": "직접 제작", "url": "", "credit": ""})

    def test_credit_lines(self):
        lines = credits(self.check(self.item, self.item | {"start": 5, "end": 6},
                                   self.item | {"start": 6, "end": 7, "license": "직접 제작"}))
        self.assertEqual(lines, ["자료: Size / Kim, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/), "
                                 "https://example.org/a (크기 조정 및 자름)"])

    def test_area_matches_the_footage(self):
        self.assertEqual(area(BASE | {"segments": [[0, 1, 0.5]]}, 0, (1920, 1080)), (1080, 1082, -40))
        self.assertEqual(area(BASE | {"layout": "full", "segments": [[0, 1, 0.5]]}, 0, (1920, 1080)), (1080, 1920, 0))


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
class RenderTests(unittest.TestCase):
    def test_only_a_cue_with_a_written_volume_is_lowered_in_the_mp4(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            video(root / "long.mp4", "red")
            plan = {"shorts": [BASE | {"segments": [[0, 4, 0.5]], "narration_cues": [
                {"start": 0.5, "end": 1.5, "text": "그대로"},
                {"start": 2.5, "end": 3.5, "text": "전환", "volume": 0}]}]}
            (root / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
            subprocess.run([sys.executable, str(ROOT / "shorts/build.py")], check=True, stdout=subprocess.DEVNULL,
                           env=os.environ | {
                               "SHORTS_PLAN": str(root / "plan.json"), "SHORTS_SOURCE": str(root / "long.mp4"),
                               "SHORTS_OUTPUT": str(root / "out"), "SHORTS_PNG": str(root / "png"),
                               "SHORTS_WORK": str(root), "SHORTS_SPEED": "1.0", "SHORTS_END_FADE": "0.1"})

            def loudness(start):
                log = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(start), "-t", "0.6", "-i",
                                      str(root / "out/s1.mp4"), "-af", "volumedetect", "-f", "null", "-"],
                                     capture_output=True, text=True, check=True).stderr
                return float(log.split("mean_volume: ")[1].split(" dB")[0])
            self.assertGreater(loudness(0.7), -40)
            self.assertLess(loudness(2.7), -60)
            self.assertGreater(loudness(1.7), -40)

    def test_second_source_and_inserts_reach_mp4_and_draft(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            video(root / "long.mp4", "red")
            video(root / "b.mp4", "blue", size="96x128", rate=44100, layout="mono")
            video(root / "clip.mp4", "red", seconds=2)
            Image.new("RGB", (300, 200), (0, 200, 0)).save(root / "a.png")
            own = {"license": "직접 제작"}
            plan = resolve({
                "sources": {"b": {"file": "b.mp4", "source": "Other", "source_url": "https://youtu.be/abcdefghijk"}},
                "shorts": [BASE | {
                    "segments": [[0, 2, 0.5], ["b:1", "b:3", 0.5]], "captions": [["b:1.2", "b:2", "hello"]],
                    "narration_cues": [{"start": 0.2, "end": 1.8, "text": "설명 한 줄"}],
                    "inserts": [{"start": 0.5, "end": 1.5, "file": "a.png", **own},
                                {"start": "b:2", "end": "b:2.5", "file": "clip.mp4", **own}]}]}, root)
            (root / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
            env = os.environ | {
                "SHORTS_PLAN": str(root / "plan.json"), "SHORTS_SOURCE": str(root / "long.mp4"),
                "SHORTS_OUTPUT": str(root / "out"), "SHORTS_PNG": str(root / "png"), "SHORTS_WORK": str(root),
                "SHORTS_DRAFTS": str(root / "drafts"), "SHORTS_SPEED": "1.0", "SHORTS_END_FADE": "0.1"}
            subprocess.run([sys.executable, str(ROOT / "shorts/build.py")], env=env, check=True,
                           stdout=subprocess.DEVNULL)
            result = root / "out/s1.mp4"
            seen = [colour_at(result, t) for t in (0.2, 1.0, 1.8, 2.5, 3.2, 3.8)]
            self.assertEqual(seen, ["red", "green", "red", "blue", "red", "blue"])
            streams = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                               "-of", "csv=p=0", str(result)], text=True)
            self.assertAlmostEqual(float(streams), 4.0, delta=0.05)

            # The draft is built up to pycapcut's own output; registering it in CapCut is mocked.
            spec = importlib.util.spec_from_file_location("capcut_under_test", ROOT / "shorts/capcut.py")
            module = importlib.util.module_from_spec(spec)
            with patch.dict(os.environ, env), patch("capcut_mac.create_mac98_draft"), patch("builtins.print"):
                spec.loader.exec_module(module)
            draft = json.loads((root / "drafts/s1/draft_content.json").read_text(encoding="utf-8"))
            paths = {m["id"]: Path(m["path"]).name for m in draft["materials"]["videos"]}
            tracks = {t["name"]: t["segments"] for t in draft["tracks"]}
            main = [(paths[s["material_id"]], s["source_timerange"]["start"]) for s in tracks["main"]]
            self.assertEqual(main, [
                ("long.mp4", 0), ("long.mp4", 200_000), ("long.mp4", 1_800_000), ("b.mp4", 1_000_000)])
            over = [(paths[s["material_id"]], s["target_timerange"]["start"], s["target_timerange"]["duration"])
                    for s in tracks["inserts"]]
            self.assertEqual(over, [("s1_insert1.png", 500_000, 1_000_000), ("s1_insert2.mp4", 3_000_000, 500_000)])
            self.assertEqual(len(tracks["source"]), 2)
            line = next(t for t in draft["materials"]["texts"]
                        if t["id"] == tracks["narration"][0]["material_id"])
            style = json.loads(line["content"])["styles"][0]
            self.assertTrue(style["bold"])
            self.assertEqual(len(style["shadows"]), 1)
            self.assertFalse(line.get("background_alpha"))


if __name__ == "__main__":
    unittest.main()
