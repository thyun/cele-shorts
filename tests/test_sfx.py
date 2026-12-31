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

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "shorts"))
from sfx import CATALOG, sound_effects
from sources import GAP, resolve, restore

SHORT = {"id": "s1", "layout": "center", "title": "First line\nSecond line", "title_highlights": ["First"],
         "source": "Main", "captions": [], "segments": [[1, 4, 0.5]]}


def tone(path, silence, seconds, quiet=False):
    subprocess.run(["ffmpeg", "-v", "error", "-n", "-f", "lavfi", "-i", f"sine=1000:d={seconds}", "-af",
                    f"adelay={round(silence * 1000)}:all=1", str(path)], check=True)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
class SoundEffectTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.sounds = self.root / "sounds"
        self.sounds.mkdir()
        tone(self.sounds / CATALOG["띠딩2"][0], 0, 1.3)
        tone(self.sounds / CATALOG["물음표"][0], CATALOG["물음표"][1], 0.8)
        env = patch.dict(os.environ, {"SHORTS_SFX_DIR": str(self.sounds)})
        env.start()
        self.addCleanup(env.stop)

    def test_names_times_and_volumes_are_checked(self):
        found = sound_effects(SHORT | {"sound_effects": [{"at": 2, "name": "물음표"}]})[0]
        self.assertEqual((found["skip"], found["volume"]), (1.1, 1.0))
        for item in ({"at": 2, "name": "없는소리"}, {"at": 9, "name": "띠딩2"}, {"at": 2, "name": "띠딩2", "volume": 0},
                     {"at": 2}, {"at": 2, "name": "와우"}, {"at": 2, "name": "띠딩2", "end": 3}):
            with self.subTest(item=item), self.assertRaises(ValueError):
                sound_effects(SHORT | {"sound_effects": [item]})
        self.assertEqual(sound_effects(SHORT), [])

    def test_time_may_point_at_another_source(self):
        (self.root / "b.mp4").write_bytes(b"x")
        plan = {"sources": {"b": {"file": "b.mp4", "source": "O", "source_url": "https://youtu.be/abcdefghijk"}},
                "shorts": [SHORT | {"segments": [["b:1", "b:3", 0.5]], "sound_effects": [{"at": "b:1.5", "name": "띠딩2"}]}]}
        resolved = resolve(plan, self.root)
        self.assertEqual(resolved["shorts"][0]["sound_effects"][0]["at"], GAP + 1.5)
        self.assertEqual(restore(resolved), plan)

    def test_effect_is_heard_at_its_time_in_mp4_and_draft(self):
        source = self.root / "long.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-n", "-f", "lavfi", "-i", "color=red:s=128x72:r=30:d=5",
                        "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-c:v", "libx264", "-c:a", "aac",
                        "-shortest", str(source)], check=True)
        plan = {"shorts": [SHORT | {"sound_effects": [
            {"at": 2, "name": "물음표"}, {"at": 2.5, "name": "띠딩2", "volume": 0.5}]}]}
        (self.root / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
        env = {"SHORTS_PLAN": str(self.root / "plan.json"), "SHORTS_SOURCE": str(source),
               "SHORTS_OUTPUT": str(self.root / "out"), "SHORTS_PNG": str(self.root / "png"),
               "SHORTS_WORK": str(self.root), "SHORTS_DRAFTS": str(self.root / "drafts"),
               "SHORTS_SPEED": "1.0", "SHORTS_END_FADE": "0.1"}
        subprocess.run([sys.executable, str(ROOT / "shorts/build.py")], env=os.environ | env, check=True,
                       capture_output=True)
        result = self.root / "out/s1.mp4"

        def loud(start, seconds=0.2):
            log = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(start), "-t", str(seconds), "-i", str(result),
                                  "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True,
                                 check=True).stderr
            return float(log.split("mean_volume: ")[1].split(" dB")[0])
        self.assertLess(loud(0.6), -60)       # nothing before 1.0 s of output
        self.assertGreater(loud(1.05), -40)   # heard at once although the file starts silent
        self.assertLess(loud(2.85, 0.1), -60)
        duration = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                            "-of", "csv=p=0", str(result)], text=True)
        self.assertAlmostEqual(float(duration), 3.0, delta=0.05)

        spec = importlib.util.spec_from_file_location("capcut_sfx_test", ROOT / "shorts/capcut.py")
        module = importlib.util.module_from_spec(spec)
        with patch.dict(os.environ, env), patch("capcut_mac.create_mac98_draft"), patch("builtins.print"):
            spec.loader.exec_module(module)
        draft = json.loads((self.root / "drafts/s1/draft_content.json").read_text(encoding="utf-8"))
        tracks = [t["segments"] for t in draft["tracks"] if t["type"] == "audio"]
        self.assertEqual(sorted((s["target_timerange"]["start"], s["source_timerange"]["start"], s["volume"])
                                for t in tracks for s in t),
                         [(1_000_000, 1_100_000, 1.0), (1_500_000, 0, 0.5)])


if __name__ == "__main__":
    unittest.main()
