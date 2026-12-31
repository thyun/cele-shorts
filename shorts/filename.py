"""File names made from the upload title, shared by both renderers, CapCut and publish."""
import unicodedata


def safe_title(title):
    """The title as a file name: "/" and ":" become full-width, whitespace collapses."""
    title = unicodedata.normalize("NFC", title or "")
    title = "".join(" " if unicodedata.category(c).startswith("C") else c for c in title)
    title = title.replace("/", "／").replace(":", "：")
    return " ".join(title.split()).strip(" .")


def output_name(short):
    """Stem of the short's MP4 and SRT: its upload title, or its ID when it has none."""
    return safe_title(short.get("upload_title")) or short["id"]


def check_upload_title(short):
    title = short.get("upload_title")
    if title is not None and (not isinstance(title, str) or not title.strip() or "\n" in title):
        raise ValueError(f"{short['id']}: upload_title은 줄바꿈 없는 한 줄 문자열이어야 합니다")
