"""First-screen mockups: a real frame with title and first caption, before any video is made.

python shorts/concepts.py work/DATE/concepts/concepts.json
Items: id, clip (beside the JSON), time, crop [x0, y0, x1, y1] as fractions, title,
title_highlights, title_names, caption, source. Writes card_ID.png and cards.png there.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter


def main(path):
    here = path.resolve().parent
    items = json.loads(path.read_text(encoding="utf-8"))
    tmp = Path(tempfile.mkdtemp())
    # build.py reads its plan from the environment when imported.
    (tmp / "plan.json").write_text('{"shorts": []}')
    os.environ |= {"SHORTS_PLAN": str(tmp / "plan.json"), "SHORTS_SOURCE": "unused",
                   "SHORTS_OUTPUT": str(tmp), "SHORTS_PNG": str(tmp)}
    import build
    import layout

    layer, cards = str(tmp / "layer.png"), []
    for item in items:
        still = tmp / f"{item['id']}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(item["time"]), "-i", str(here / item["clip"]),
                        "-frames:v", "1", str(still)], check=True)
        image = Image.open(still).convert("RGB")
        w, h = image.size
        wide = image.resize((round(w * layout.H / h), layout.H))
        left = (wide.width - layout.W) // 2
        card = wide.crop((left, 0, left + layout.W, layout.H)).filter(ImageFilter.GaussianBlur(40))
        card = ImageEnhance.Brightness(card).enhance(0.7)
        x0, y0, x1, y1 = item["crop"]
        ratio = (y1 - y0) * h / ((x1 - x0) * w)
        if item.get("layout", "center") == "center" and abs(ratio - 1) > 0.01:
            print(f"{item['id']}: 시안 화면이 1:1이 아닙니다({ratio:.2f}). 영상과 같게 1:1로 자르세요", file=sys.stderr)
        shot = image.crop((round(w * x0), round(h * y0), round(w * x1), round(h * y1)))
        shot = shot.resize((layout.W, round(layout.W * shot.height / shot.width)), Image.LANCZOS)
        card.paste(shot, (0, (layout.H - shot.height) // 2 - 40))
        card = card.convert("RGBA")
        white = (255, 255, 255, 255)
        build.title_png(layer, {"highlight_color": [1.0, 0.55, 0.35], **item})
        card.alpha_composite(Image.open(layer))
        build.text_png(layer, item["caption"], build.caption_font(item["caption"]), build.CAPTION_Y, white,
                       build.CAPTION_STROKE, center=True)
        card.alpha_composite(Image.open(layer))
        build.text_png(layer, f"출처: {item['source']}", layout.SOURCE_SIZE, layout.SOURCE_Y, white,
                       layout.SOURCE_STROKE, center=True, face=layout.ui_font)
        card.alpha_composite(Image.open(layer))
        card = card.convert("RGB")
        card.save(here / f"card_{item['id']}.png")
        cards.append(card.resize((540, 960)))
    sheet = Image.new("RGB", (560 * len(cards) - 20, 960), "white")
    for i, card in enumerate(cards):
        sheet.paste(card, (i * 560, 0))
    sheet.save(here / "cards.png")
    print(here / "cards.png")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
