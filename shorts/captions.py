"""Styled bottom captions: per-caption colours, highlighted words and
word-by-word "pop" reveal.

Plan fields (all optional; omitted means the original plain white captions):
- ``caption_animation``: ``"none"`` (default), ``"typewriter"`` or ``"pop"``.
  ``typewriter`` (default for new work since 2026-12-01) is not rendered by us:
  the MP4 shows each caption whole and still, and the CapCut draft gives each
  caption CapCut's own 打字机 (typewriter) intro, timed so the last word
  appears about when it is spoken. ``pop`` (earlier work) renders a
  word-by-word reveal into the MP4 and step segments into CapCut.
- ``caption_styles``: list with one object per ``captions`` entry. Keys:
  ``color`` [r, g, b] 0–1 (default white), ``highlights`` substrings of the
  caption drawn in ``highlight_color`` (default the title's highlight colour),
  ``word_times`` source-time start of each word (default: estimated from
  character counts across the caption's source range).
"""
import math

from title_style import highlight_color

ANIMATIONS = {"none", "pop", "typewriter"}
TYPEWRITER_MIN = 0.2  # shortest typewriter reveal, output seconds
STYLE_KEYS = {"color", "highlights", "highlight_color", "word_times"}
WHITE = (1.0, 1.0, 1.0)
POP_SECONDS = 0.16   # output-time length of the enlarge-and-settle motion
POP_SCALE = 1.35     # starting size of a newly revealed word


def styled(short):
    return short.get("caption_animation", "none") == "pop" or "caption_styles" in short


def animated(short):
    """True when we render the reveal ourselves (MP4 frames, CapCut step segments)."""
    return short.get("caption_animation", "none") == "pop"


def typewriter(short):
    """True when the reveal is left to CapCut's typewriter text animation."""
    return short.get("caption_animation", "none") == "typewriter"


def typewriter_seconds(short, index, oa, ob, to_out):
    """Output-seconds length of the CapCut typewriter intro for one caption.

    The typewriter reveals characters at an even pace. The length is chosen so
    the last word starts appearing at its spoken time (``word_times``), which
    keeps the whole line in step with speech without per-word segments.
    """
    text = short["captions"][index][2]
    spans = word_spans(text)
    last = to_out(word_times(short, index)[-1], oa)
    before = spans[-1][0]  # characters shown before the last word starts
    length = (last - oa) * len(text) / before if before else (ob - oa) * 0.5
    return max(min(TYPEWRITER_MIN, ob - oa), min(length, ob - oa))


def _color(value, name, sid):
    if (not isinstance(value, (list, tuple)) or len(value) != 3
            or not all(isinstance(c, (int, float)) and 0 <= c <= 1 for c in value)):
        raise ValueError(f"{sid}: {name}는 0~1 사이 숫자 3개여야 합니다")
    return tuple(value)


def words(text):
    return text.split()


def _style(short, index):
    styles = short.get("caption_styles")
    return styles[index] if styles is not None else {}


def estimate_word_times(start, end, text):
    """Start time of each word, spread over [start, end) by character count."""
    parts = words(text)
    total = sum(len(w) for w in parts)
    times, done = [], 0
    for w in parts:
        times.append(start + (end - start) * done / total)
        done += len(w)
    return times


def word_times(short, index):
    a, b, text = short["captions"][index]
    return list(_style(short, index).get("word_times") or estimate_word_times(a, b, text))


def caption_colors(short, index):
    """(base colour, [(start, end, colour), ...]) with character ranges of the caption text."""
    style = _style(short, index)
    text = short["captions"][index][2]
    base = tuple(style.get("color", WHITE))
    accent = tuple(style.get("highlight_color", highlight_color(short)))
    spans = []
    for keyword in sorted(style.get("highlights", []), key=len, reverse=True):
        start = text.find(keyword)
        while start != -1:
            end = start + len(keyword)
            if not any(s < end and start < e for s, e, _ in spans):
                spans.append((start, end, accent))
            start = text.find(keyword, end)
    return base, sorted(spans)


def word_spans(text):
    """Character (start, end) of each space-separated word."""
    spans, pos = [], 0
    for w in words(text):
        start = text.index(w, pos)
        spans.append((start, start + len(w)))
        pos = start + len(w)
    return spans


def pop_scale(age):
    """Scale of the newest word ``age`` output-seconds after it appears."""
    if age < 0 or age >= POP_SECONDS:
        return 1.0
    remaining = 1 - age / POP_SECONDS
    return 1 + (POP_SCALE - 1) * remaining * remaining


def validate(short):
    sid = short["id"]
    if short.get("caption_animation", "none") not in ANIMATIONS:
        raise ValueError(f"{sid}: caption_animation은 none, typewriter 또는 pop이어야 합니다")
    if "caption_styles" not in short:
        return
    styles = short["caption_styles"]
    if not isinstance(styles, list) or len(styles) != len(short["captions"]):
        raise ValueError(f"{sid}: caption_styles는 captions와 같은 길이의 목록이어야 합니다")
    for (a, b, text), style in zip(short["captions"], styles):
        if not isinstance(style, dict) or set(style) - STYLE_KEYS:
            raise ValueError(f"{sid}: 잘못된 자막 스타일 {style!r}")
        for key in ("color", "highlight_color"):
            if key in style:
                _color(style[key], key, sid)
        highlights = style.get("highlights", [])
        if (not isinstance(highlights, list)
                or any(not isinstance(h, str) or not h.strip() or h not in text for h in highlights)):
            raise ValueError(f"{sid}: 강조어는 해당 자막 '{text}'에 포함돼야 합니다")
        if "word_times" in style:
            times = style["word_times"]
            if (not isinstance(times, list) or len(times) != len(words(text))
                    or not all(isinstance(t, (int, float)) and math.isfinite(t) for t in times)
                    or not all(a - 1e-6 <= t < b for t in times)
                    or any(x >= y for x, y in zip(times, times[1:]))):
                raise ValueError(
                    f"{sid}: word_times는 '{text}'의 단어 수({len(words(text))})만큼 "
                    "자막 구간 안에서 증가하는 시각이어야 합니다")
