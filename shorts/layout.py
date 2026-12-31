"""Text layout shared by the MP4 renderer and the CapCut draft.

Title and caption style follow the user's hand-adjusted CapCut project
2026-12-02-whoo-cream-v2-s1_shoot_day-mac98 (saved 2026-12-02): font
"카페24 단정해" (CapCut resource 7528305055972199681), title size 18 italic with
line spacing 0.17, caption size 14, disclosure size 6. Pixel values for the MP4
were measured on the cover CapCut saved for that project: size 18 in this font
draws the title lines 99px tall and 989px / 559px wide, centred at x 540, ink
centres 208.5 and 340.5. Source and disclosure keep CapCut's system font, drawn
with AppleSDGothicNeo as measured on 2026-12-01-yoona-mask-v3-s1_mask_daily-mac98.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))

# Title and caption font. The CapCut draft points at CapCut's own cached copy;
# the MP4 uses the copy kept in this repository.
TEXT_FONT_ID = "7528305055972199681"
TEXT_FONT_TITLE = "카페24 단정해"
TEXT_FONT = os.path.join(HERE, "fonts", f"capcut-{TEXT_FONT_ID}.ttf")
CAPCUT_TEXT_FONT = os.path.expanduser(
    "~/Movies/CapCut/User Data/Cache/effect/7528305055972199681/"
    "0e4893968fe2d82714917f69c69826aa/font.ttf")
if not os.path.isfile(CAPCUT_TEXT_FONT):
    CAPCUT_TEXT_FONT = TEXT_FONT
# Source/disclosure font (CapCut system font in the draft).
UI_FONT = "/System/Library/Fonts/AppleSDGothicNeo.ttc"

TEXT_PX_PER_SIZE = 95 / 18   # MP4 pixels per CapCut size unit, title/caption font
UI_PX_PER_SIZE = 84 / 13     # same for the system font

# CapCut text size, transform_y (centre, +1 top / -1 bottom), border width.
TITLE_CC = {"size": 18.0, "y": 0.7069, "line_spacing": 0.17, "border": 30.0,
            "italic_degree": 10}
CAPTION_CC = {"size": 14.0, "y": -0.46875, "border": 40.0}
SOURCE_CC = {"size": 7.0, "y": -0.6359, "border": 25.0}
DISCLOSURE_CC = {"size": 6.0}
# Mid-video narration line (2026-12-02): on the caption line, which has no
# dialogue caption at that moment. Bold gothic with a soft shadow and no box
# (2026-12-31 user choice; the dark box looked dated), so the channel's voice
# reads differently from the speaker's outlined words.
NARRATION_CC = {"size": 9.9, "y": CAPTION_CC["y"],
                "shadow": {"alpha": 0.9, "diffuse": 30.0, "distance": 3.0, "angle": -90.0}}

TITLE_SIZE = round(TITLE_CC["size"] * TEXT_PX_PER_SIZE)      # 95
TITLE_LINE_PITCH = 132                                        # measured line-to-line distance
TITLE_STROKE = 8
TITLE_MAX_WIDTH = W - 80
TITLE_ITALIC = math.tan(math.radians(TITLE_CC["italic_degree"]))
CAPTION_SIZE = round(CAPTION_CC["size"] * TEXT_PX_PER_SIZE)  # 74
CAPTION_STROKE = 9
CAPTION_MAX_WIDTH = W - 120
SOURCE_SIZE = round(SOURCE_CC["size"] * UI_PX_PER_SIZE)      # 45
SOURCE_STROKE = 3
DISCLOSURE_SIZE = round(DISCLOSURE_CC["size"] * UI_PX_PER_SIZE)  # 39
NARRATION_SIZE = round(NARRATION_CC["size"] * UI_PX_PER_SIZE)  # 64
NARRATION_BLUR = 7
# AppleSDGothicNeo ink sits about 3px above CapCut's text when drawn with
# anchor "mm"; the title font needs no correction.
UI_INK_OFFSET = 3


def centre_y(transform_y, offset=0):
    """MP4 pixel y for a CapCut transform_y, as an anchor="mm" position."""
    return H / 2 * (1 - transform_y) + offset


# Optional affiliate disclosure, left-aligned on the source line (size and left
# edge from the 2026-12-02 CapCut edit). Off by default since 2026-12-08 (user
# request); a plan's "disclosure" string turns it on for that short.
DISCLOSURE_TEXT = ""
DISCLOSURE_LEFT = 42  # MP4 pixels from the left edge to the ink


def disclosure(short):
    text = short.get("disclosure", DISCLOSURE_TEXT)
    if not isinstance(text, str) or "\n" in text:
        raise ValueError("disclosure must be a single-line string")
    return text.strip()


def disclosure_transform_x(text):
    """CapCut transform_x that puts the text's left edge at DISCLOSURE_LEFT."""
    probe = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    width = probe.textlength(text, font=ui_font(DISCLOSURE_SIZE))
    return (DISCLOSURE_LEFT + width / 2) / (W / 2) - 1


TITLE_Y = centre_y(TITLE_CC["y"])
CAPTION_Y = centre_y(CAPTION_CC["y"])
SOURCE_Y = centre_y(SOURCE_CC["y"], UI_INK_OFFSET)


def font(size):
    """Title and caption font."""
    return ImageFont.truetype(TEXT_FONT, size)


def ui_font(size):
    """Source and disclosure font."""
    f = ImageFont.truetype(UI_FONT, size)
    try:
        f.set_variation_by_name("Bold")
    except Exception:
        pass
    return f


def narration_font(size):
    """Bold face of the system gothic; a .ttc needs the face index, not a variation."""
    for index in range(20):
        try:
            f = ImageFont.truetype(UI_FONT, size, index=index)
        except OSError:
            break
        if f.getname() == ("Apple SD Gothic Neo", "Bold"):
            return f
    return ui_font(size)


def fit_size(text, size, max_width, minimum=30, face=None):
    """Largest size (step 2) at or below ``size`` whose line fits ``max_width``."""
    probe = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    lines, face = text.split("\n"), face or font
    while size > minimum and max(probe.textlength(l, font=face(size)) for l in lines) > max_width:
        size -= 2
    return size


def capcut_size(spec, px, nominal_px):
    """CapCut size that shrinks with the MP4 when a long line was fitted smaller."""
    return round(spec["size"] * px / nominal_px, 2)


def capcut_font(material, italic=False):
    """Point a pycapcut text material (and every style run) at the title/caption font."""
    import json
    import uuid
    content = json.loads(material["content"])
    for style in content["styles"]:
        style["font"] = {"path": CAPCUT_TEXT_FONT, "id": TEXT_FONT_ID}
        if italic:
            style["italic"] = True
    material["content"] = json.dumps(content, ensure_ascii=False)
    material.update({
        "font_path": CAPCUT_TEXT_FONT,
        "font_resource_id": TEXT_FONT_ID,
        "font_source_platform": 1,
        "fonts": [{
            "id": str(uuid.uuid4()).upper(), "resource_id": TEXT_FONT_ID,
            "third_resource_id": "", "category_id": "user", "category_name": "최근 사용",
            "source_platform": 1, "path": CAPCUT_TEXT_FONT, "effect_id": TEXT_FONT_ID,
            "title": TEXT_FONT_TITLE, "team_id": "", "file_uri": "", "request_id": "",
        }],
    })
    if italic:
        material["italic_degree"] = TITLE_CC["italic_degree"]
