"""Snap segment boundaries to the real pauses in the source audio (2026-12-18).

Segment edges are chosen from YouTube auto-caption word times, which are only
0.1s precise, often 0.2~0.5s off and have no word end times. Before rendering,
each edge is checked against the loudness of the audio around it (20ms frames;
a frame is quiet when it is well below the speech level nearby, so the threshold
adapts to each source's background noise):

* an edge inside a pause moves to the speech side of that pause, so the cut
  keeps a short lead-in (start) or tail (end) and drops the rest of the pause;
* an edge inside speech moves outwards to the nearest pause within
  ``SEARCH`` seconds, so a word is not cut in half;
* when no pause is found (music under the voice, fast speech) the edge stays
  and a warning is reported.

An edge never moves inside a caption, caption word time, narration cue, visual
label or note that belongs to its segment, and edges between two segments that
continue each other in the source are left alone. Segments holding a narration
cue are intentionally silent stretches and are not touched. A plan turns the
step off with ``"boundary_snap": false`` on the short.
"""
import copy
import os
import re
import subprocess

from sources import locate, table_of

SEARCH = 0.5          # seconds searched on each side of an edge
MIN_PAUSE = 0.08      # shortest quiet stretch counted as a pause
LEAD_IN = 0.04        # kept before the first sound of a segment
TAIL = 0.10           # kept after the last sound (lets the syllable decay)
CONTINUOUS_GAP = 0.05  # segments closer than this in the source are one take


FRAME = 0.02          # loudness is measured in 20ms frames
CONTEXT = 1.0         # extra audio on each side used to judge what is quiet here
MIN_CONTRAST = 10.0   # dB between speech and the quiet floor, else no pause is trusted
QUIET_SHARE = 0.3     # threshold = floor + this share of (speech - floor)


def frame_levels(source, start, end):
    """[(time, RMS dB)] for 20ms frames of the source audio in [start, end]."""
    start = max(0.0, start)
    result = subprocess.run([
        "ffmpeg", "-hide_banner", "-nostats", "-ss", f"{start:.3f}", "-t", f"{end - start:.3f}",
        "-i", str(source), "-vn", "-ac", "1", "-ar", "16000",
        "-af", f"asetnsamples=n={round(16000 * FRAME)}:p=0,astats=metadata=1:reset=1,"
               "ametadata=print:key=lavfi.astats.Overall.RMS_level",
        "-f", "null", "-",
    ], capture_output=True, text=True, check=True)
    levels, time = [], None
    for line in result.stderr.splitlines():
        found = re.search(r"pts_time:(-?[\d.]+)", line)
        if found:
            time = float(found.group(1)) + start
            continue
        found = re.search(r"RMS_level=(\S+)", line)
        if found and time is not None:
            value = found.group(1)
            levels.append((time, -120.0 if "inf" in value else float(value)))
    return levels


def quiet_threshold(levels):
    """dB under which a frame counts as quiet, judged from the audio around the edge.

    SHORTS_SILENCE_DB fixes it instead. None when speech and floor are too close
    (music or crowd noise under the voice) for a pause to be trusted."""
    if os.environ.get("SHORTS_SILENCE_DB"):
        return float(os.environ["SHORTS_SILENCE_DB"])
    values = sorted(db for _, db in levels)
    if len(values) < 10:
        return None
    floor, loud = values[len(values) // 10], values[len(values) * 9 // 10]
    if loud - floor < MIN_CONTRAST:
        return None
    return floor + QUIET_SHARE * (loud - floor)


def detect_pauses(source, start, end):
    """Pauses (absolute source seconds) of at least MIN_PAUSE overlapping [start, end]."""
    levels = frame_levels(source, start - CONTEXT, end + CONTEXT)
    threshold = quiet_threshold(levels)
    if threshold is None:
        return []
    pauses, opened = [], None
    for time, db in levels + [(levels[-1][0] + FRAME, 0.0)] if levels else []:
        if db < threshold:
            opened = time if opened is None else opened
        elif opened is not None:
            if time - opened >= MIN_PAUSE:
                pauses.append((round(opened, 3), round(time, 3)))
            opened = None
    return [(a, b) for a, b in pauses if b >= start and a <= end]


def snap_start(t, pauses):
    """New start for an edge at t, or None when no pause is close enough."""
    for s0, s1 in pauses:
        if s0 <= t <= s1:                       # in a pause: start just before the speech
            return max(s0, s1 - LEAD_IN)
    before = [s1 for s0, s1 in pauses if s1 <= t and t - s1 <= SEARCH]
    return max(before) - LEAD_IN if before else None  # in speech: back to the word onset


def snap_end(t, pauses):
    for s0, s1 in pauses:
        if s0 <= t <= s1:                       # in a pause: end just after the speech
            return min(s1, s0 + TAIL)
    after = [(s0, s1) for s0, s1 in pauses if s0 >= t and s0 - t <= SEARCH]
    if not after:
        return None
    s0, s1 = min(after)
    return min(s1, s0 + TAIL)


def _timed_points(short):
    """Source times that must stay inside the segment they belong to."""
    points = []
    for start, end, *_ in short.get("captions", []):
        points += [start, end]
    for style in short.get("caption_styles", []) or []:
        points += list((style or {}).get("word_times", []))
    for start, end, *_ in short.get("visual_labels", []):
        points += [start, end]
    for start, end, *_ in short.get("editorial_notes", []):
        points += [start, end]
    for item in short.get("inserts", []):
        points += [item["start"], item["end"]]
    points += [item["at"] for item in short.get("sound_effects", [])]
    return points


def snap_short(short, pauses_for):
    """Return (new short, report). ``pauses_for(start, end)`` lists the pauses there."""
    report = []
    if short.get("boundary_snap", True) is False:
        return short, report
    snapped = copy.deepcopy(short)
    segments = snapped["segments"]
    cues = short.get("narration_cues", [])
    points = _timed_points(short)
    for index, (a, b, center) in enumerate(segments):
        if any(a <= cue["start"] and cue["end"] <= b for cue in cues):
            continue
        inside = [p for p in points if a - 1e-6 <= p <= b + 1e-6]
        earliest = min(inside, default=b)
        latest = max(inside, default=a)
        new_a, new_b = a, b
        previous = segments[index - 1] if index else None
        following = segments[index + 1] if index + 1 < len(segments) else None
        for edge in ("start", "end"):
            t = a if edge == "start" else b
            neighbour = previous if edge == "start" else following
            if neighbour and abs((neighbour[1] if edge == "start" else neighbour[0]) - t) < CONTINUOUS_GAP:
                continue
            pauses = pauses_for(t - SEARCH, t + SEARCH)
            new = (snap_start if edge == "start" else snap_end)(t, pauses)
            if new is None:
                report.append({"segment": index, "edge": edge, "from": t, "to": t,
                               "status": "warning", "reason": "가까운 무음을 찾지 못함(배경음·빠른 말일 수 있음)"})
                continue
            # Stop halfway to a neighbouring segment's source range (no repeated audio).
            others = [s for j, s in enumerate(short["segments"]) if j != index]
            if edge == "start":
                floor = max([(s[1] + a) / 2 + 0.005 for s in others if s[1] <= a + 1e-6], default=0.0)
                new = round(max(min(floor, a), min(new, earliest)), 3)
                new_a = new
            else:
                ceiling = min([(b + s[0]) / 2 - 0.005 for s in others if s[0] >= b - 1e-6], default=float("inf"))
                new = round(min(max(ceiling, b), max(new, latest)), 3)
                new_b = new
            if abs(new - t) >= 0.005:
                report.append({"segment": index, "edge": edge, "from": t, "to": new, "status": "moved"})
        if new_b <= new_a:
            raise ValueError(f"{short['id']}: 무음 보정 후 구간 {index}가 비었습니다")
        segments[index] = [new_a, new_b, center]
    return snapped, report


def snap_plan(plan, source):
    """Snap every short of a plan; returns (new plan, {short id: report})."""
    snapped, reports = copy.deepcopy(plan), {}
    table = table_of(plan, source)

    def pauses(start, end):
        # The middle of the window is the edge itself, so it names the right source.
        entry, middle = locate(table, (start + end) / 2)
        base, half = (start + end) / 2 - middle, (end - start) / 2
        return [(base + a, base + b) for a, b in detect_pauses(entry["path"], middle - half, middle + half)]

    for i, short in enumerate(plan["shorts"]):
        snapped["shorts"][i], reports[short["id"]] = snap_short(
            short, pauses)
    return snapped, reports
