"""Text layout shared by the MP4 renderer and the CapCut draft.

The CapCut values were taken from the user's hand-adjusted CapCut project
2026-12-01-yoona-mask-v3-s1_mask_daily-mac98 (saved 2026-12-01). Pixel values
for the MP4 were measured on that project's 1080x1920 cover frame: CapCut text
size 13 renders the title at the width of an 84px AppleSDGothicNeo Bold line.
"""
from PIL import Image, ImageDraw, ImageFont

FONT = "/System/Library/Fonts/AppleSDGothicNeo.ttc"
W, H = 1080, 1920
PX_PER_SIZE = 84 / 13  # MP4 pixels per CapCut text size unit

# CapCut text size, transform_y (centre, +1 top / -1 bottom), border width.
TITLE_CC = {"size": 13.0, "y": 0.7069, "line_spacing": 0.22, "border": 30.0}
CAPTION_CC = {"size": 11.0, "y": -0.46875, "border": 40.0}
SOURCE_CC = {"size": 7.0, "y": -0.6359, "border": 25.0}

TITLE_SIZE = round(TITLE_CC["size"] * PX_PER_SIZE)      # 84
TITLE_LINE_PITCH = 99                                    # measured line-to-line distance
TITLE_STROKE = 7
TITLE_MAX_WIDTH = W - 150
CAPTION_SIZE = round(CAPTION_CC["size"] * PX_PER_SIZE)  # 71
CAPTION_STROKE = 9
CAPTION_MAX_WIDTH = W - 120
SOURCE_SIZE = round(SOURCE_CC["size"] * PX_PER_SIZE)    # 45
SOURCE_STROKE = 3
# Drawing with anchor "mm" puts Korean ink about 3px above the metric centre;
# this keeps the MP4 ink where CapCut draws it.
INK_OFFSET = 3


def centre_y(transform_y):
    """MP4 pixel y for a CapCut transform_y, as an anchor="mm" position."""
    return H / 2 * (1 - transform_y) + INK_OFFSET


# Affiliate disclosure, left-aligned on the source line (2026-12-01 request).
# A plan may set "disclosure" to other wording, or "" to leave it out.
DISCLOSURE_TEXT = "수수료 지급"
DISCLOSURE_LEFT = 60  # MP4 pixels from the left edge


def disclosure(short):
    text = short.get("disclosure", DISCLOSURE_TEXT)
    if not isinstance(text, str) or "\n" in text:
        raise ValueError("disclosure must be a single-line string")
    return text.strip()


def disclosure_transform_x(text):
    """CapCut transform_x that puts the text's left edge at DISCLOSURE_LEFT."""
    probe = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    width = probe.textlength(text, font=font(SOURCE_SIZE))
    return (DISCLOSURE_LEFT + width / 2) / (W / 2) - 1


TITLE_Y = centre_y(TITLE_CC["y"])
CAPTION_Y = centre_y(CAPTION_CC["y"])
SOURCE_Y = centre_y(SOURCE_CC["y"])


def font(size):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_name("Bold")
    except Exception:
        pass
    return f


def fit_size(text, size, max_width, minimum=30):
    """Largest size (step 2) at or below ``size`` whose line fits ``max_width``."""
    probe = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    lines = text.split("\n")
    while size > minimum and max(probe.textlength(l, font=font(size)) for l in lines) > max_width:
        size -= 2
    return size


def capcut_size(spec, px, nominal_px):
    """CapCut size that shrinks with the MP4 when a long line was fitted smaller."""
    return round(spec["size"] * px / nominal_px, 2)
