"""Several source videos in one short (2026-12-31 request).

A plan names extra videos in ``sources``; any source time may then point at one
of them by writing it as ``"b:12.5"`` (12.5 seconds into source ``b``). Plain
numbers keep meaning the job's main video, ``long.mp4``::

    "sources": {"b": {"file": "b.mp4", "source": "채널명", "source_url": "https://...",
                      "source_title": "...", "volume": 1.0}}
    "segments": [[10.0, 12.0, 0.5], ["b:3.2", "b:6.0", 0.5]]

Internally each source gets its own stretch of one long numeric timeline, so
captions, narration cues and pause snapping work unchanged on plain numbers.
"""
import copy
import math
import re
import subprocess
from pathlib import Path

GAP = 100_000.0  # seconds between sources on the internal timeline
KEY = r"[a-z][a-z0-9_]{0,15}"
FIELDS = {"file", "source", "source_url", "source_title", "volume", "permission"}


def _map_times(plan, change):
    """Copy of plan with ``change`` applied to every source time."""
    plan = copy.deepcopy(plan)
    for short in plan["shorts"]:
        for key in ("segments", "captions", "visual_labels", "editorial_notes"):
            if key in short:
                short[key] = [[change(row[0]), change(row[1]), *row[2:]] for row in short[key]]
        for style in short.get("caption_styles") or []:
            if style and "word_times" in style:
                style["word_times"] = [change(t) for t in style["word_times"]]
        for key in ("narration_cues", "inserts"):
            for item in short.get(key) or []:
                for edge in ("start", "end"):
                    if isinstance(item, dict) and edge in item:
                        item[edge] = change(item[edge])
        for item in short.get("sound_effects") or []:
            if isinstance(item, dict) and "at" in item:
                item["at"] = change(item["at"])
    return plan


def resolve(plan, work):
    """Plan with numeric times only and a ``_sources`` table (main video first)."""
    work = Path(work).resolve()
    extra = plan.get("sources", {})
    if not isinstance(extra, dict):
        raise ValueError("sources는 {키: 원본 정보} 형식이어야 합니다")
    table = [{"key": "", "path": str(work / "long.mp4"), "source": None, "volume": 1.0}]
    for key, item in extra.items():
        if not re.fullmatch(KEY, key):
            raise ValueError(f"원본 키는 영문 소문자로 시작하는 짧은 이름이어야 합니다: {key}")
        if not isinstance(item, dict) or set(item) - FIELDS:
            raise ValueError(f"원본 {key}: 알 수 없는 항목이 있습니다")
        for field in ("file", "source", "source_url"):
            if not isinstance(item.get(field), str) or not item[field].strip():
                raise ValueError(f"원본 {key}: {field}가 필요합니다")
        path = (work / item["file"]).resolve()
        if not path.is_relative_to(work) or not path.is_file():
            raise ValueError(f"원본 {key}: 작업 폴더 안에 파일이 없습니다: {item['file']}")
        volume = item.get("volume", 1.0)
        if isinstance(volume, bool) or not isinstance(volume, (int, float)) or not 0 <= volume <= 4:
            raise ValueError(f"원본 {key}: volume은 0~4여야 합니다")
        table.append({"key": key, "path": str(path), "source": item["source"].strip(),
                      "volume": float(volume)})
    index = {entry["key"]: k for k, entry in enumerate(table)}

    def number(value):
        if not isinstance(value, str):
            if isinstance(value, (int, float)) and value >= GAP:
                raise ValueError(f"원본 시각이 너무 큽니다: {value}")
            return value
        found = re.fullmatch(rf"({KEY}):(\d+(?:\.\d+)?)", value.strip())
        if not found or found.group(1) not in index:
            raise ValueError(f"원본 시각을 읽을 수 없습니다: {value!r} (예: \"b:12.5\")")
        return index[found.group(1)] * GAP + float(found.group(2))

    resolved = _map_times(plan, number)
    for short in resolved["shorts"]:
        for start, end, *_ in short["segments"]:
            if int(start // GAP) != int(end // GAP):
                raise ValueError(f"{short['id']}: 한 구간의 시작과 끝은 같은 원본이어야 합니다")
    resolved["_sources"] = table
    return resolved


def table_of(plan, main):
    """The resolved source table; plans without one use ``main`` alone."""
    return plan.get("_sources") or [{"key": "", "path": str(main), "source": None, "volume": 1.0}]


def locate(table, t):
    """(source entry, seconds within that source) for an internal time."""
    k = int(t // GAP)
    return table[k], t - k * GAP


def written(table, t):
    """An internal time as it is written in plan.json."""
    entry, local = locate(table, t)
    return f"{entry['key']}:{f'{local:.3f}'.rstrip('0').rstrip('.')}" if entry["key"] else t


def restore(plan):
    """Inverse of resolve, for the plan saved beside the result."""
    table = plan["_sources"]
    plan = _map_times(plan, lambda t: written(table, t))
    del plan["_sources"]
    return plan


def label_windows(short, table, windows, inserts=()):
    """On-screen source labels as (text, output start, output end).

    ``windows`` are the segments' output (start, end); ``inserts`` are
    (start, end, credit). A credited insert replaces the label while it shows."""
    runs = []
    for (a, _, _), (oa, ob) in zip(short["segments"], windows):
        text = f"출처: {locate(table, a)[0]['source'] or short['source']}"
        if runs and runs[-1][0] == text:
            runs[-1] = (text, runs[-1][1], ob)
        else:
            runs.append((text, oa, ob))
    for start, end, credit in inserts:
        if not credit:
            continue
        cut = []
        for text, oa, ob in runs:
            if end <= oa or ob <= start:
                cut.append((text, oa, ob))
                continue
            if oa < start:
                cut.append((text, oa, start))
            if end < ob:
                cut.append((text, end, ob))
        runs = cut + [(f"자료: {credit}", start, end)]
    return sorted(runs, key=lambda run: run[1])


def _mean_volume(path, start, end):
    result = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-ss", f"{start}", "-t", f"{end - start}",
         "-i", path, "-vn", "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True, text=True, check=True)
    found = re.search(r"mean_volume: (-?[\d.]+) dB", result.stderr)
    return float(found.group(1)) if found else None


def volume_gaps(short, table, limit=4.0):
    """[(key, suggested volume)] for extra sources much louder or quieter than the first used one."""
    levels = {}
    for a, b, _ in short["segments"]:
        entry, start = locate(table, a)
        level = _mean_volume(entry["path"], start, start + b - a)
        if level is not None:
            total, seconds = levels.get(entry["key"], (0.0, 0.0))
            levels[entry["key"]] = (total + 10 ** (level / 10) * (b - a), seconds + b - a)
    if len(levels) < 2:
        return []
    mean = {key: 10 * math.log10(total / seconds) for key, (total, seconds) in levels.items()}
    base = mean.get("", next(iter(mean.values())))
    result = []
    for entry in table:
        if entry["key"] and entry["key"] in mean:
            now = mean[entry["key"]] + 20 * math.log10(max(entry["volume"], 1e-6))
            if abs(now - base) > limit:
                result.append((entry["key"], round(min(4, 10 ** ((base - mean[entry["key"]]) / 20)), 2)))
    return result
