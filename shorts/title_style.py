import re

HIGHLIGHT_RGB = (1.0, 0.88, 0.2)
# Celebrity names in the title get their own colour (2026-12-20 request), picked
# from these so it stays apart from whatever highlight colour the short uses.
NAME_PALETTE = ((1.0, 0.85, 0.2), (0.35, 0.85, 1.0), (1.0, 0.5, 0.75), (0.75, 0.55, 1.0))
MIN_NAME_DISTANCE = 0.35  # RGB distance a name colour keeps from the highlight colour


def _color(short, key, default):
    color = short.get(key, default)
    if (not isinstance(color, (list, tuple)) or len(color) != 3
            or any(not isinstance(c, (int, float)) or not 0 <= c <= 1 for c in color)):
        raise ValueError(f"{short['id']}: {key} must be three values between 0 and 1")
    return tuple(color)


def _distance(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def highlight_color(short):
    return _color(short, "highlight_color", HIGHLIGHT_RGB)


def title_names(short):
    """Celebrity names written in the title (``title_names``), coloured apart."""
    names = short.get("title_names", [])
    if not isinstance(names, list) or any(
            not isinstance(n, str) or not n.strip() or "\n" in n or n not in short["title"]
            for n in names):
        raise ValueError(f"{short['id']}: title_names must list names that appear in the title")
    return names


def name_color(short):
    """``name_color``, or the palette colour farthest from the highlight colour."""
    accent = highlight_color(short)
    if "name_color" not in short:
        return max(NAME_PALETTE, key=lambda c: _distance(c, accent))
    color = _color(short, "name_color", None)
    if _distance(color, accent) < MIN_NAME_DISTANCE:
        raise ValueError(f"{short['id']}: name_color is too close to highlight_color")
    return color


def title_parts(short):
    title = short["title"]
    lines = title.split("\n")
    if len(lines) != 2 or not all(line.strip() for line in lines):
        raise ValueError(f"{short['id']}: title must contain exactly two nonempty lines")
    keywords = short["title_highlights"]
    if not keywords or any(not word or "\n" in word or word not in title for word in keywords):
        raise ValueError(f"{short['id']}: provide title keywords present on one line")
    if not short["source"].strip() or "\n" in short["source"]:
        raise ValueError(f"{short['id']}: provide a single-line source")
    accent, names = highlight_color(short), title_names(short)
    person = name_color(short) if names else None
    parts = []
    for line in lines:
        # Colour per character: keywords first, names on top of them.
        colors = [None] * len(line)
        for words, color in ((keywords, accent), (names, person)):
            for word in sorted(words, key=len, reverse=True):
                for m in re.finditer(re.escape(word), line):
                    colors[m.start():m.end()] = [color] * (m.end() - m.start())
        spans, start = [], 0
        for i in range(1, len(line) + 1):
            if i == len(line) or colors[i] != colors[start]:
                if colors[start] is not None:
                    spans.append((start, i, colors[start]))
                start = i
        parts.append((line, spans))
    return parts


def title_ranges(short):
    """[(start, end, colour)] over the whole two-line title string."""
    ranges = []
    offset = 0
    for line, spans in title_parts(short):
        ranges.extend((offset + start, offset + end, color) for start, end, color in spans)
        offset += len(line) + 1
    return ranges
