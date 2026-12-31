"""Pictures and clips shown over the footage while its sound goes on (2026-12-31 request).

    "inserts": [{"start": 12.0, "end": 14.4, "file": "assets/size.jpg",
                 "license": "CC BY 4.0", "credit": "만든 사람", "title": "자료 이름",
                 "url": "https://...", "from": 0, "focus": [0.5, 0.5], "fit": "cover"}]

``start``/``end`` are source times inside one segment, as for narration cues.
The insert covers exactly the footage area; title, captions, narration and
source label stay on top. Only licences allowed by docs/product-research.md
pass, and ``credits.txt`` in the output folder lists what the description needs.
"""
import re
import subprocess
from pathlib import Path

from PIL import Image, ImageFilter, ImageOps

from crop import frame_height, segment_crop

IMAGES = {".jpg", ".jpeg", ".png", ".webp"}
VIDEOS = {".mp4", ".mov", ".webm", ".mkv", ".m4v"}
KEYS = {"start", "end", "file", "license", "credit", "title", "url", "from", "focus", "fit"}
OWN = "직접 제작"
LONG = 3.0  # output seconds; longer inserts get a warning


def check_licence(value):
    """"by" when a credit is required, else "free"; raises for anything not allowed."""
    text = " ".join(str(value or "").split())
    if text == OWN or re.fullmatch(r"(?i)cc0( 1\.0)?|public domain|퍼블릭 도메인", text) \
            or re.fullmatch(r"무료 스톡: .+", text):
        return "free"
    if re.fullmatch(r"(?i)cc[ -]by( [1-4]\.0)?", text):
        return "by"
    raise ValueError(f"쓸 수 없거나 확인되지 않은 라이선스: {text or '없음'} "
                     f"(가능: CC0, 퍼블릭 도메인, CC BY, '무료 스톡: 사이트명', '{OWN}')")


def _duration(path):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)], text=True))


def inserts(short, work, speed):
    """Validated inserts with absolute ``path``, ``segment`` index and output ``seconds``."""
    sid, work, result = short["id"], Path(work).resolve(), []
    items = short.get("inserts", [])
    if not isinstance(items, list):
        raise ValueError(f"{sid}: inserts는 목록이어야 합니다")
    for k, item in enumerate(items, 1):
        where = f"{sid}: 삽입 자료 {k}"
        if not isinstance(item, dict) or not {"start", "end", "file", "license"} <= set(item) or set(item) - KEYS:
            raise ValueError(f"{where}에는 start·end·file·license와 정해진 선택 항목만 씁니다")
        start, end = item["start"], item["end"]
        if not all(isinstance(v, (int, float)) for v in (start, end)) or not start < end:
            raise ValueError(f"{where}의 시각이 잘못됐습니다")
        segment = next((i for i, (a, b, _) in enumerate(short["segments"]) if a <= start and end <= b), None)
        if segment is None:
            raise ValueError(f"{where}는 한 영상 구간 안에 있어야 합니다")
        if any(start < other["end"] and other["start"] < end for other in result):
            raise ValueError(f"{where}가 다른 삽입 자료와 겹칩니다")
        path = (work / str(item["file"])).resolve()
        if not path.is_relative_to(work) or not path.is_file():
            raise ValueError(f"{where}: 작업 폴더 안에 파일이 없습니다: {item['file']}")
        suffix = path.suffix.lower()
        if suffix not in IMAGES | VIDEOS:
            raise ValueError(f"{where}: 지원하지 않는 파일 형식 {suffix}")
        try:
            kind = check_licence(item["license"])
        except ValueError as exc:
            raise ValueError(f"{where}: {exc}") from None
        if kind == "by" and not str(item.get("credit") or "").strip():
            raise ValueError(f"{where}: CC BY 자료는 만든 사람(credit)을 적어야 합니다")
        if item["license"] != OWN and not str(item.get("url") or "").startswith("https://"):
            raise ValueError(f"{where}: 자료를 받은 https 주소(url)가 필요합니다")
        focus = item.get("focus", [0.5, 0.5])
        if not (isinstance(focus, list) and len(focus) == 2
                and all(isinstance(v, (int, float)) and 0 <= v <= 1 for v in focus)):
            raise ValueError(f"{where}: focus는 0~1 좌표 두 개여야 합니다")
        if item.get("fit", "cover") not in {"cover", "contain"}:
            raise ValueError(f"{where}: fit은 cover 또는 contain이어야 합니다")
        begin, seconds = item.get("from", 0), (end - start) / speed
        if isinstance(begin, bool) or not isinstance(begin, (int, float)) or begin < 0:
            raise ValueError(f"{where}: from은 0 이상이어야 합니다")
        if suffix in VIDEOS and begin + seconds > _duration(path) + 0.02:
            raise ValueError(f"{where}: 영상이 필요한 길이 {seconds:.1f}초보다 짧습니다")
        result.append(item | {"path": str(path), "segment": segment, "seconds": seconds, "from": begin,
                              "focus": focus, "fit": item.get("fit", "cover"), "video": suffix in VIDEOS,
                              "credit": str(item.get("credit") or "").strip()})
    return result


def area(short, segment, source_size):
    """(width, height, vertical offset) of the footage in the 1080x1920 frame."""
    fill = frame_height(short)
    if fill is not None:
        return 1080, fill + fill % 2, 0
    width, height, _ = segment_crop(short, segment, source_size)
    # 2px spare hides rounding differences with ffmpeg's own scaling.
    return 1080, 2 * round(1080 * height * source_size[1] / (width * source_size[0]) / 2) + 2, -40


def prepare(item, size, target):
    """Write the insert at exactly ``size`` once; returns its path (PNG or silent MP4)."""
    target = Path(f"{target}{'.mp4' if item['video'] else '.png'}")
    if target.is_file():
        return str(target)
    w, h = size
    if item["video"]:
        x, y = item["focus"]
        cover = f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}:(iw-ow)*{x}:(ih-oh)*{y}"
        if item["fit"] == "contain":
            cover = (f"split[a][b];[a]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},gblur=sigma=40[c];"
                     f"[b]scale={w}:{h}:force_original_aspect_ratio=decrease[d];[c][d]overlay=(W-w)/2:(H-h)/2")
        subprocess.run(["ffmpeg", "-v", "error", "-n", "-ss", str(item["from"]), "-i", item["path"],
                        # A few spare frames; the timeline cuts them off.
                        "-filter_complex", f"[0:v]{cover},setsar=1,fps=30,tpad=stop_mode=clone:stop_duration=0.2,format=yuv420p[v]",
                        "-map", "[v]", "-t", f"{item['seconds'] + 0.1:.3f}", "-an", "-c:v", "libx264", "-crf", "18", str(target)], check=True)
        return str(target)
    image = ImageOps.exif_transpose(Image.open(item["path"])).convert("RGBA")
    flat = Image.new("RGBA", image.size, "white")
    flat.alpha_composite(image)
    image = flat.convert("RGB")
    result = ImageOps.fit(image, (w, h), Image.LANCZOS, centering=tuple(item["focus"]))
    if item["fit"] == "contain":
        result = result.filter(ImageFilter.GaussianBlur(40))
        small = ImageOps.contain(image, (w, h), Image.LANCZOS)
        result.paste(small, ((w - small.width) // 2, (h - small.height) // 2))
    result.save(target)
    return str(target)


def credits(items):
    """Description lines for every third-party insert."""
    lines = []
    for item in items:
        if item["license"] == OWN:
            continue
        name = " / ".join(v for v in (str(item.get("title") or "").strip(), item["credit"]) if v)
        version = re.search(r"[1-4]\.0", item["license"])
        deed = (f" (https://creativecommons.org/licenses/by/{version.group()}/)"
                if version and check_licence(item["license"]) == "by" else "")
        line = f"자료: {name + ', ' if name else ''}{item['license']}{deed}, {item['url']} (크기 조정 및 자름)"
        if line not in lines:
            lines.append(line)
    return lines
