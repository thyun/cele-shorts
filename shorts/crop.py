import json
import subprocess


def source_dimensions(path):
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height", "-of", "json", str(path),
        ],
        capture_output=True, text=True, check=True,
    )
    streams = json.loads(result.stdout).get("streams", [])
    if not streams or not streams[0].get("width") or not streams[0].get("height"):
        raise ValueError(f"영상 크기를 확인할 수 없습니다: {path}")
    return streams[0]["width"], streams[0]["height"]


OUTPUT_WIDTH = 1080
OUTPUT_HEIGHT = 1920


LAYOUTS = ("full", "center")


def layout_mode(short):
    """"full" (footage fills the screen) or "center" (1:1 footage centred on a blurred
    background, title and source in the margins). Chosen per short (2026-12-17).

    Plans written before the ``layout`` key count as "full" when they set
    ``frame_height``; a plan with neither key is rejected so the choice is explicit."""
    value = short.get("layout")
    if value is None:
        if "frame_height" in short:
            return "full"
        raise ValueError(f"{short['id']}: layout을 full 또는 center로 지정해야 합니다")
    if value not in LAYOUTS:
        raise ValueError(f"{short['id']}: layout은 full 또는 center여야 합니다")
    if value == "center" and "frame_height" in short:
        raise ValueError(f"{short['id']}: layout이 center이면 frame_height를 쓰지 않습니다")
    return value


def frame_height(short):
    """Output pixel height of the footage, or None for the centre (width-first) layout.

    In the full layout the crop width follows from the crop height so the footage
    fills OUTPUT_WIDTH x frame_height; frame_height defaults to 1920 (whole screen)
    and may be lowered to 960~1919 when enlarging the source loses too much detail.
    """
    if layout_mode(short) == "center":
        return None
    value = short.get("frame_height", OUTPUT_HEIGHT)
    if not isinstance(value, int) or isinstance(value, bool) or not 960 <= value <= OUTPUT_HEIGHT:
        raise ValueError(f"{short['id']}: frame_height는 960~1920 사이 정수여야 합니다")
    return value


def segment_crop(short, index, source_size=None):
    crops = short.get("segment_crops")
    override = crops[index] if crops is not None else {}
    source_size = source_size or (16, 9)
    aspect = source_size[0] / source_size[1]
    square_width = min(1.0, 1 / aspect)
    square_height = min(1.0, aspect)
    square_top = (1 - square_height) / 2
    has_crop_override = "crop_width" in short or "crop_height" in short
    height = override.get("height", short.get("crop_height", square_height))
    top = override.get("top", 0.0 if has_crop_override else square_top)
    fill = frame_height(short)
    if fill is not None and "width" not in override and isinstance(height, (int, float)):
        # Same aspect as the output frame, so nothing is letterboxed.
        width = min(1.0, height / aspect * OUTPUT_WIDTH / fill)
        return width, height, top
    if (fill is None and "height" in override and "width" not in override
            and "crop_width" not in short and isinstance(height, (int, float))):
        # Centre layout: a closer crop stays 1:1, so the footage keeps its size on screen.
        return min(1.0, height / aspect), height, top
    return override.get("width", short.get("crop_width", square_width)), height, top


def uneven_segments(short, sizes):
    """[(segment index, footage height px)] that are not 1:1 in the centre layout.

    ``sizes`` holds each segment's source (width, height). Footage that changes
    height from cut to cut looks restless (2026-12-31 user feedback), so the CLI
    rejects it unless the short explains why in ``mixed_crop``."""
    if frame_height(short) is not None:
        return []
    result = []
    for index, (w, h) in enumerate(sizes):
        width, height, _ = segment_crop(short, index, (w, h))
        pixels = round(OUTPUT_WIDTH * height * h / (width * w))
        if abs(pixels - OUTPUT_WIDTH) > OUTPUT_WIDTH * 0.01:
            result.append((index, pixels))
    return result


def validate_crops(short):
    frame_height(short)
    for key, default in (("crop_width", 0.4), ("crop_height", 0.75)):
        value = short.get(key, default)
        if not isinstance(value, (int, float)) or not 0 < value <= 1:
            raise ValueError(f"{short['id']}: {key}는 0보다 크고 1 이하여야 합니다")
    if "segment_crops" in short:
        crops = short["segment_crops"]
        if not isinstance(crops, list) or len(crops) != len(short["segments"]):
            raise ValueError(f"{short['id']}: segment_crops는 영상 구간별 목록이어야 합니다")
        for crop in crops:
            if not isinstance(crop, dict) or set(crop) - {"width", "height", "top"}:
                raise ValueError(f"{short['id']}: 잘못된 구간 크롭 설정")
    for index in range(len(short["segments"])):
        width, height, top = segment_crop(short, index)
        if (not all(isinstance(value, (int, float)) for value in (width, height, top))
                or not (0 < width <= 1 and 0 < height <= 1 and 0 <= top <= 1 - height)):
            raise ValueError(f"{short['id']}: 구간 크롭이 원본 범위를 벗어납니다")
