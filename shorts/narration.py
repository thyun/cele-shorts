"""Narration: pre-made intro/outro clips and mid-video narration cues.

``narration_cues`` (2026-12-02 request) is a list of
``{"start": s, "end": s, "text": "...", "volume": 0.25}`` in source seconds.
Each cue marks a stretch with no spoken dialogue (no caption overlaps it)
inside one segment. The renderer only prepares it: the MP4 shows the
narration line in its own boxed style, and the CapCut draft gets a
``narration`` text segment (to be voiced with CapCut's text-to-speech in the
app) while the original audio under it is lowered to ``volume``. No voice is
generated here.
"""
import json
import subprocess
import sys
from pathlib import Path

CUE_KEYS = {"start", "end", "text", "volume"}
DEFAULT_VOLUME = 0.25
# Rough pace of a Korean TTS voice, in characters (spaces excluded) per
# second. Only used to warn that a line may outlast its window.
TTS_CHARS_PER_SECOND = 6.5


def narration_clips(short, work):
    clips = {}
    for position in ("intro", "outro"):
        key = f"narration_{position}"
        if key not in short:
            continue
        item = short[key]
        if not isinstance(item, dict) or not isinstance(item.get("video"), str) or not isinstance(item.get("text"), str) or not item["text"].strip():
            raise ValueError(f"{short['id']}: {key}에 영상 경로와 자막이 필요합니다")
        path = (Path(work) / item["video"]).resolve()
        if not path.is_relative_to(Path(work).resolve()) or not path.is_file():
            raise ValueError(f"{short['id']}: {key} 영상은 작업 폴더 안의 파일이어야 합니다")
        probe = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries",
             "format=duration:stream=codec_type,width,height", "-of", "json", str(path)],
            check=True, capture_output=True, text=True,
        )
        info = json.loads(probe.stdout)
        duration = float(info["format"]["duration"])
        videos = [stream for stream in info["streams"] if stream["codec_type"] == "video"]
        if not 2 <= duration <= 4 or not videos or (videos[0].get("width"), videos[0].get("height")) != (1080, 1920) or not any(stream["codec_type"] == "audio" for stream in info["streams"]):
            raise ValueError(f"{short['id']}: {key}는 영상과 음성이 있는 2~4초 길이의 1080x1920 클립이어야 합니다")
        clips[position] = {"path": str(path), "text": item["text"], "duration": duration}
    return clips


def narration_cues(short):
    """Validated cues as dicts with ``start``, ``end``, ``text``, ``volume``, in plan order."""
    sid = short["id"]
    cues = short.get("narration_cues", [])
    if not isinstance(cues, list):
        raise ValueError(f"{sid}: narration_cues는 목록이어야 합니다")
    result = []
    for k, cue in enumerate(cues, 1):
        if not isinstance(cue, dict) or not {"start", "end", "text"} <= set(cue) or set(cue) - CUE_KEYS:
            raise ValueError(f"{sid}: 내레이션 {k}에는 start·end·text(선택 volume)만 지정합니다")
        start, end, text = cue["start"], cue["end"], cue["text"]
        volume = cue.get("volume", DEFAULT_VOLUME)
        if not all(isinstance(v, (int, float)) for v in (start, end, volume)) or not start < end:
            raise ValueError(f"{sid}: 내레이션 {k}의 시각이 잘못됐습니다")
        if not 0 <= volume <= 1:
            raise ValueError(f"{sid}: 내레이션 {k}의 volume은 0~1이어야 합니다")
        if not isinstance(text, str) or not text.strip() or "\n" in text:
            raise ValueError(f"{sid}: 내레이션 {k} 문구는 비어 있지 않은 한 줄이어야 합니다")
        if not any(a <= start and end <= b for a, b, _ in short["segments"]):
            raise ValueError(f"{sid}: 내레이션 {k}는 한 영상 구간 안에 있어야 합니다")
        for a, b, line in short["captions"]:
            if start < b and a < end:
                raise ValueError(f"{sid}: 내레이션 {k}가 대사 자막 '{line}'과 겹칩니다. 대사가 없는 구간에 넣으세요")
        for other in result:
            if start < other["end"] and other["start"] < end:
                raise ValueError(f"{sid}: 내레이션 {k}가 다른 내레이션과 겹칩니다")
        result.append({"start": float(start), "end": float(end), "text": text.strip(),
                       "volume": float(volume)})
    return result


def check_cue_lengths(short, speed):
    """Warn (stderr) when a line likely takes longer to speak than its output window."""
    for cue in narration_cues(short):
        window = (cue["end"] - cue["start"]) / speed
        estimate = len(cue["text"].replace(" ", "")) / TTS_CHARS_PER_SECOND
        if estimate > window + 0.2:
            print(f"{short['id']}: 내레이션 '{cue['text']}'은 약 {estimate:.1f}초로 "
                  f"구간 {window:.1f}초보다 길 수 있습니다. CapCut에서 길이를 확인하세요",
                  file=sys.stderr)


def volume_pieces(a, b, cues):
    """Split source range [a, b] at cue edges: (start, end, volume) pieces in order."""
    cuts = sorted({a, b, *(t for c in cues for t in (c["start"], c["end"]) if a < t < b)})
    pieces = []
    for start, end in zip(cuts, cuts[1:]):
        volume = next((c["volume"] for c in cues if c["start"] <= start and end <= c["end"]), 1.0)
        pieces.append((start, end, volume))
    return pieces
