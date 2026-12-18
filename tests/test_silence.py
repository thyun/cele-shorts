import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shorts"))
from silence import LEAD_IN, TAIL, detect_pauses, snap_short


def fixed(pauses):
    return lambda start, end: [p for p in pauses if p[1] >= start and p[0] <= end]


class SnapTests(unittest.TestCase):
    def short(self, segments, captions=()):
        return {"id": "t", "segments": segments, "captions": list(captions)}

    def test_edges_in_pauses_move_to_the_speech_side(self):
        # speech 10.3~12.4, pauses 9.9~10.3 and 12.4~12.9
        short = self.short([[10.0, 12.8, 0.5]], [[10.4, 12.3, "말"]])
        snapped, report = snap_short(short, fixed([(9.9, 10.3), (12.4, 12.9)]))
        self.assertEqual(snapped["segments"][0][:2], [round(10.3 - LEAD_IN, 3), round(12.4 + TAIL, 3)])
        self.assertEqual([r["status"] for r in report], ["moved", "moved"])
        self.assertEqual(short["segments"][0], [10.0, 12.8, 0.5])  # input untouched

    def test_edges_in_speech_move_outwards_to_the_nearest_pause(self):
        short = self.short([[10.2, 12.3, 0.5]], [[10.3, 12.2, "말"]])
        snapped, _ = snap_short(short, fixed([(9.7, 10.0), (12.5, 12.9)]))
        self.assertEqual(snapped["segments"][0][:2], [round(10.0 - LEAD_IN, 3), round(12.5 + TAIL, 3)])

    def test_captions_are_never_cut(self):
        # The pause ends after the caption already started: keep the caption start.
        short = self.short([[10.0, 12.0, 0.5]], [[10.1, 11.95, "말"]])
        snapped, _ = snap_short(short, fixed([(9.8, 10.4), (11.5, 11.6)]))
        self.assertEqual(snapped["segments"][0][:2], [10.1, 12.0])

    def test_no_pause_is_a_warning_and_the_edge_stays(self):
        short = self.short([[10.0, 12.0, 0.5]])
        snapped, report = snap_short(short, fixed([]))
        self.assertEqual(snapped["segments"], short["segments"])
        self.assertEqual({r["status"] for r in report}, {"warning"})

    def test_continuous_cuts_narration_segments_and_opt_out_are_left_alone(self):
        pauses = fixed([(9.8, 10.2), (11.9, 12.3), (19.8, 20.2), (21.9, 22.3)])
        continuous = self.short([[10.0, 12.0, 0.5], [12.01, 14.0, 0.5]])
        snapped, _ = snap_short(continuous, pauses)
        self.assertEqual(snapped["segments"][0][1], 12.0)
        self.assertEqual(snapped["segments"][1][0], 12.01)
        cue = self.short([[20.0, 22.0, 0.5]]) | {
            "narration_cues": [{"start": 20.0, "end": 22.0, "text": "다음은"}]}
        self.assertEqual(snap_short(cue, pauses)[0]["segments"], cue["segments"])
        off = self.short([[10.0, 12.0, 0.5]]) | {"boundary_snap": False}
        self.assertEqual(snap_short(off, pauses), (off, []))

    def test_edges_do_not_reach_into_another_segment(self):
        short = self.short([[10.0, 12.0, 0.5], [12.2, 14.0, 0.5]])
        snapped, _ = snap_short(short, fixed([(12.05, 12.5)]))
        self.assertLess(snapped["segments"][0][1], snapped["segments"][1][0])
        # Both edges in speech, each wanting to move towards the other.
        near = self.short([[10.0, 12.0, 0.5], [12.1, 14.0, 0.5]])
        snapped, _ = snap_short(near, fixed([(9.7, 9.9), (11.7, 11.8), (12.3, 12.6)]))
        self.assertLess(snapped["segments"][0][1], snapped["segments"][1][0])


@unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg required")
class DetectPausesTests(unittest.TestCase):
    def test_finds_the_pause_in_real_audio(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "tone.m4a"
            # tone 0~1s, silence 1~1.5s, tone 1.5~2.5s
            subprocess.run([
                "ffmpeg", "-v", "error", "-n",
                "-f", "lavfi", "-i", "sine=frequency=440:duration=2.5",
                "-af", "volume=enable='between(t,1,1.5)':volume=0",
                "-c:a", "aac", str(source),
            ], check=True)
            pauses = detect_pauses(source, 0.6, 2.0)
            self.assertEqual(len(pauses), 1)
            start, end = pauses[0]
            self.assertAlmostEqual(start, 1.0, delta=0.05)
            self.assertAlmostEqual(end, 1.5, delta=0.05)


if __name__ == "__main__":
    unittest.main()
