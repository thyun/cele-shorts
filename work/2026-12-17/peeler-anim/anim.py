"""Render the peeler story as an original 2D animation short (1080x1920, 30 fps).

Usage: python anim.py OUTPUT_DIR [--preview t1,t2,...]
Characters and props come only from characters.py (fixed designs).
Narration: audio/<line id>.wav (macOS `say`, see script.json).
"""
import json
import math
import random
import subprocess
import sys
import wave
from pathlib import Path

import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import characters as C

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
W, H, FPS = 1080, 1920, 30
GAP, TAIL, SR = 0.18, 0.9, 48000
TITLE_FONT = str(ROOT / "shorts/fonts/capcut-7528305055972199681.ttf")
UI_FONT = "/System/Library/Fonts/AppleSDGothicNeo.ttc"
YELLOW = (255, 217, 51)
_fonts = {}


def font(size, ui=False):
    key = (size, ui)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(UI_FONT if ui else TITLE_FONT, size, index=6 if ui else 0)
    return _fonts[key]


# --- timeline ----------------------------------------------------------------
SCRIPT = json.loads((HERE / "script.json").read_text(encoding="utf-8"))


def read_wav(path):
    with wave.open(str(path)) as w:
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    return data


LINES = []
t = 0.25
for line in SCRIPT["lines"]:
    audio = read_wav(HERE / "audio" / f"{line['id']}.wav")
    dur = len(audio) / SR
    env = np.array([np.sqrt(np.mean(audio[int(i * SR / FPS):int((i + 1) * SR / FPS)] ** 2) + 1e-9)
                    for i in range(int(dur * FPS) + 1)])
    LINES.append(dict(line, start=t, dur=dur, audio=audio, env=env / (env.max() + 1e-9)))
    t += dur + GAP
TOTAL = t - GAP + TAIL


def at(time):
    """(line index, local seconds, progress 0..1 over the line's slot)."""
    for i, ln in enumerate(LINES):
        end = LINES[i + 1]["start"] if i + 1 < len(LINES) else TOTAL
        if time < end:
            u = max(0.0, time - ln["start"])
            return i, u, min(1.0, u / (end - ln["start"]))
    return len(LINES) - 1, TOTAL, 1.0


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def pop(x):
    """0→1 with overshoot, for stamps and bubbles."""
    x = max(0.0, min(1.0, x))
    return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2 if x < 1 else 1.0


def blink(time, seed=0):
    return (time * 1.0 + seed * 0.37) % 3.1 < 0.12


# --- backgrounds -----------------------------------------------------------------
def bg_room(ctx, warm=True):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *(1.0, 0.95, 0.86) if warm else (0.93, 0.95, 1.0))
    g.add_color_stop_rgb(1, *(0.98, 0.86, 0.72) if warm else (0.84, 0.88, 0.97))
    ctx.set_source(g); ctx.paint()
    ctx.rectangle(0, 1330, W, H - 1330); ctx.set_source_rgba(0.55, 0.38, 0.25, 0.25); ctx.fill()


def bg_snow(ctx, time, night=False):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *(0.30, 0.42, 0.66) if night else (0.66, 0.80, 0.95))
    g.add_color_stop_rgb(1, *(0.62, 0.72, 0.90) if night else (0.92, 0.95, 1.0))
    ctx.set_source(g); ctx.paint()
    # onion-dome silhouette skyline (generic, our own)
    ctx.set_source_rgba(1, 1, 1, 0.45)
    for k, (x, h) in enumerate(((120, 260), (330, 200), (560, 300), (800, 230), (990, 270))):
        ctx.rectangle(x - 55, 1330 - h, 110, h)
        ctx.move_to(x - 55, 1330 - h); ctx.curve_to(x - 60, 1330 - h - 70, x - 5, 1330 - h - 90, x, 1330 - h - 140)
        ctx.curve_to(x + 5, 1330 - h - 90, x + 60, 1330 - h - 70, x + 55, 1330 - h)
        ctx.fill()
    ctx.rectangle(0, 1330, W, H - 1330); ctx.set_source_rgb(0.97, 0.98, 1.0); ctx.fill()
    rnd = random.Random(7)
    for _ in range(70):
        x0, y0, sp, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(60, 140), rnd.uniform(4, 10)
        y = (y0 + time * sp) % H
        x = x0 + 18 * math.sin(time * 1.3 + y0)
        ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 0.85); ctx.fill()


def bg_sepia(ctx):
    g = cairo.RadialGradient(W / 2, 900, 100, W / 2, 900, 1100)
    g.add_color_stop_rgb(0, 0.99, 0.92, 0.78); g.add_color_stop_rgb(1, 0.82, 0.68, 0.50)
    ctx.set_source(g); ctx.paint()


def bg_burst(ctx, color, time):
    ctx.set_source_rgb(*color); ctx.paint()
    ctx.save(); ctx.translate(W / 2, 900); ctx.rotate(time * 0.25)
    for k in range(16):
        ctx.move_to(0, 0)
        ctx.arc(0, 0, 1500, k * math.pi / 8, k * math.pi / 8 + math.pi / 16)
        ctx.close_path()
        ctx.set_source_rgba(1, 1, 1, 0.16); ctx.fill()
    ctx.restore()


# --- small helpers -------------------------------------------------------------------
def bubble(ctx, x, y, w, h, tail_x, tail_y, scale=1.0, fill=(1, 1, 1)):
    ctx.save(); ctx.translate(x, y); ctx.scale(scale, scale); ctx.translate(-x, -y)
    C._round_rect(ctx, x - w / 2, y - h / 2, w, h, 40)
    ctx.move_to(x - 30, y + h / 2 - 2); ctx.line_to(tail_x, tail_y); ctx.line_to(x + 30, y + h / 2 - 2)
    C._fill_stroke(ctx, fill, 1, 6)
    C._round_rect(ctx, x - w / 2 + 3, y - h / 2 + 3, w - 6, h - 40, 38)
    ctx.set_source_rgb(*fill); ctx.fill()
    ctx.restore()


def stamp_box(ctx, x, y, w, h, color, scale, angle):
    ctx.save(); ctx.translate(x, y); ctx.rotate(angle); ctx.scale(scale, scale)
    C._round_rect(ctx, -w / 2, -h / 2, w, h, 18)
    ctx.set_source_rgba(1, 1, 1, 0.92); ctx.fill_preserve()
    ctx.set_source_rgb(*color); ctx.set_line_width(10); ctx.stroke()
    ctx.restore()


def sweat(ctx, x, y, s):
    ctx.move_to(x, y - 30 * s); ctx.curve_to(x + 22 * s, y, x + 15 * s, y + 25 * s, x, y + 25 * s)
    ctx.curve_to(x - 15 * s, y + 25 * s, x - 22 * s, y, x, y - 30 * s)
    C._fill_stroke(ctx, (0.65, 0.85, 1.0), s, 4)


# Each scene draws shapes with cairo and returns PIL text items:
# (text, x, y, size, fill, stroke_width, rotation_deg, scale) centred at x, y.
def scene_call(ctx, u, p, ln, time):
    bg_room(ctx)
    ring = u < 1.2
    jump = -abs(math.sin(u * 12)) * 25 if 0.35 < u < 0.9 else 0
    C.draw_man(ctx, 300, 1450, 1.55, eyes="blink" if blink(time) else ("wide" if u > 0.4 else "open"),
               brows="up" if u > 0.4 else "neutral", mouth="o" if u > 0.4 else "smile",
               arms="hold", bob=jump, held=lambda c, x, y, s: C.phone(c, x + 10, y - 30, s * 1.1, 0.15 + (math.sin(u * 40) * 0.08 if ring else 0)))
    k = pop((u - 0.15) / 0.5)
    texts = []
    if k > 0:
        ctx.save(); ctx.translate(760, 760); ctx.scale(k, k)
        C._round_rect(ctx, -230, -330, 460, 660, 50); C._fill_stroke(ctx, (0.15, 0.15, 0.18), 1, 6)
        C._round_rect(ctx, -205, -300, 410, 600, 30); ctx.set_source_rgb(0.95, 0.96, 1.0); ctx.fill()
        C._round_rect(ctx, -180, -120, 330, 120, 40); ctx.set_source_rgb(0.84, 0.87, 0.93); ctx.fill()
        ctx.restore()
        texts += [("전 여친", 760, 560, int(44 * k), (40, 40, 50), 0, 0, 1, True),
                  ("6년 만의 메시지", 745, 700, int(44 * k), (40, 40, 50), 0, 0, 1, True)]
        if ring:
            for r in (1, 2):
                ctx.arc(760, 760, (240 + r * 40 + (u * 160) % 40) * k, -0.5, 0.5)
                ctx.set_source_rgba(0.95, 0.3, 0.3, 0.7); ctx.set_line_width(8); ctx.stroke()
    return texts


def scene_ask(ctx, u, p, ln, time):
    bg_snow(ctx, time)
    fi = min(len(ln["env"]) - 1, int(u * FPS))
    talk = ln["env"][fi] if u < ln["dur"] else 0
    C.draw_woman(ctx, 540, 1400, 1.35, eyes="blink" if blink(time, 2) else "open", mouth="talk" if talk > 0.08 else "smile",
                 talk=talk, arms="phone", look=0.3, held=lambda c, x, y, s: C.phone(c, x, y - 15, s))
    k = pop((u - 0.1) / 0.45)
    if k > 0:
        bubble(ctx, 560, 470, 520, 300, 600, 700, k)
        C.peeler(ctx, 470, 470, 0.85 * k, -0.6)
        texts = [("?", 680, 470, int(150 * k), (230, 50, 50), 0, 0, 1, False)]
        return texts
    return []


def scene_scam(ctx, u, p, ln, time):
    bg_room(ctx, warm=False)
    shake = math.sin(time * 30) * 6 if u < 0.4 else 0
    C.draw_man(ctx, 540 + shake, 1560, 1.9, eyes="squint", brows="furrow", mouth="wavy", arms="think")
    sweat(ctx, 760, 640, 1.4 + 0.1 * math.sin(time * 6))
    texts = []
    for k, (x, y, d) in enumerate(((220, 420, 0.0), (860, 380, 0.15), (900, 760, 0.3))):
        sc = pop((u - d) / 0.35)
        if sc > 0:
            texts.append(("?", x, y + 10 * math.sin(time * 4 + k), int(130 * sc), (60, 70, 120), 8, -12 + 12 * k, 1, False))
    sc = pop((u - 0.35) / 0.35)
    if sc > 0:
        stamp_box(ctx, 540, 520, 420, 140, (0.85, 0.15, 0.15), sc, -0.08)
        texts.append(("신종 사기?", 540, 520, int(84 * sc), (215, 40, 40), 0, 4.6, 1, False))
    return texts


def scene_broken(ctx, u, p, ln, time):
    bg_sepia(ctx)
    br = ease((u - ln["dur"] * 0.55) / 0.35)
    C.draw_woman(ctx, 540, 1520, 1.45, eyes="blink" if blink(time, 1) and br < 0.1 else ("wide" if br > 0 else "happy"),
                 brows="sad" if br > 0.5 else "neutral", mouth="o" if br > 0 else "grin", arms="hold")
    C.peeler(ctx, 540 + (0 if br == 0 else math.sin(time * 40) * 4 * (1 - br)), 1330, 1.15, -math.pi / 2, broken=br)
    texts = [("20년 전 · 사할린", 540, 380, 70, (110, 70, 30), 0, -3, 1, False)]
    if br > 0.3:
        texts.append(("뚝!", 800, 1180, int(120 * pop(br)), (230, 60, 40), 8, 10, 1, False))
    # film-frame vignette for the flashback
    ctx.set_source_rgba(0.35, 0.22, 0.10, 0.35); ctx.set_line_width(40)
    C._round_rect(ctx, 20, 20, W - 40, H - 40, 60); ctx.stroke()
    return texts


def scene_search(ctx, u, p, ln, time):
    bg_snow(ctx, time, night=True)
    half = ln["dur"] * 0.5
    texts = []
    if u < half:
        C.draw_woman(ctx, 300, 1480, 1.1, eyes="open", brows="sad", mouth="flat", arms="type", look=1)
        C.laptop(ctx, 690, 1330, 1.05)
        # globe with misses
        ctx.save(); ctx.translate(690, 930)
        ctx.arc(0, 0, 150, 0, 2 * math.pi); C._fill_stroke(ctx, (0.55, 0.78, 0.95), 1, 6)
        ctx.rotate(time * 0.8)
        for a in range(3):
            ctx.save(); ctx.rotate(a * 2.1)
            C._ellipse(ctx, 60, 10, 55, 35); ctx.set_source_rgb(0.45, 0.72, 0.45); ctx.fill()
            ctx.restore()
        ctx.restore()
        n = int(u / 0.4)
        for k in range(min(n, 4)):
            ang = k * 1.6 + 0.4
            texts.append(("X", 690 + 120 * math.cos(ang), 930 + 120 * math.sin(ang), 90, (220, 40, 40), 6, 0, 1, False))
        texts.append(("검색 결과 없음", 690, 1230, 48, (60, 60, 70), 0, 0, 1, True))
    else:
        z = ease((u - half) / 0.5)
        bg_burst(ctx, (0.98, 0.93, 0.70), time)
        C.peeler(ctx, 540, 1000, 2.6 + 0.4 * z, 0.0)
        ctx.arc(540, 790, 120 + 10 * math.sin(time * 8), 0, 2 * math.pi)
        ctx.set_source_rgba(0.95, 0.2, 0.2, 0.9 * z); ctx.set_line_width(12); ctx.stroke()
        # hangul on the label, vertical
        for k, ch in enumerate("감자칼"):
            texts.append((ch, 540, 715 + k * 62 * (2.6 + 0.4 * z) / 2.6, int(56 * (2.6 + 0.4 * z) / 2.6), (30, 30, 30), 0, 0, 1, True))
        texts.append(("한글?!", 830, 430, int(110 * pop(z)), (220, 40, 40), 8, 8, 1, False))
    return texts


def scene_korea(ctx, u, p, ln, time):
    bg_room(ctx)
    found = u > 0.9
    C.draw_man(ctx, 270, 1500, 1.15, eyes="wide" if found else ("blink" if blink(time) else "open"),
               brows="up" if found else "neutral", mouth="open" if found else "flat", arms="type", look=1)
    C.laptop(ctx, 690, 1360, 1.05)
    k = pop((u - 0.3) / 0.5)
    texts = []
    if k > 0:
        ctx.save(); ctx.translate(690, 1240); ctx.scale(k, k)
        C.peeler(ctx, -95, -10, 0.55, 0.0)
        ctx.restore()
        texts += [("MADE IN KOREA", 750, 1170, int(28 * k), (40, 40, 60), 0, 0, 1, True),
                  ("1,100원", 760, 1240, int(60 * k), (220, 40, 40), 0, 0, 1, False)]
    if found:
        sc = pop((u - 0.9) / 0.4)
        stamp_box(ctx, 540, 600, 640, 170, (0.15, 0.35, 0.75), sc, 0.05)
        texts.append(("한국에서만 판매", 540, 600, int(86 * sc), (30, 80, 190), 0, -2.9, 1, False))
    return texts


def scene_shipping(ctx, u, p, ln, time):
    bg_burst(ctx, (0.99, 0.88, 0.80), time)
    C.parcel(ctx, 540, 1110, 1.5)
    C.draw_man(ctx, 210, 1560, 0.95, eyes="wide", brows="up", mouth="open", arms="up", bob=-abs(math.sin(time * 9)) * 15)
    sc = pop((u - 0.25) / 0.35)
    texts = [("러시아행", 540, 1110, 64, (90, 60, 30), 0, 0, 1, False)]
    if sc > 0:
        stamp_box(ctx, 580, 640, 760, 230, (0.85, 0.15, 0.15), sc, -0.06)
        texts += [("배송비", 580, 580, int(62 * sc), (215, 40, 40), 0, 3.4, 1, False),
                  ("58,000원", 580, 675, int(118 * sc), (215, 40, 40), 0, 3.4, 1, False)]
    return texts


def scene_ten(ctx, u, p, ln, time):
    bg_snow(ctx, time)
    C.draw_woman(ctx, 250, 1560, 0.95, eyes="happy", mouth="grin", arms="up", bob=-abs(math.sin(time * 6)) * 12)
    texts = []
    n = min(10, int(max(0, u - 0.3) / 0.16))
    for k in range(n):
        r, c = divmod(k, 5)
        C.peeler(ctx, 480 + c * 115, 820 + r * 380, 0.85, 0.12 * math.sin(k))
    if n >= 10:
        sc = pop((u - 1.95) / 0.35)
        texts.append(("×10", 900, 1450, int(140 * sc), (220, 40, 40), 8, -8, 1, False))
    k2 = pop((u - 0.05) / 0.4)
    if k2 > 0:
        bubble(ctx, 300, 500, 400, 170, 260, 650, k2)
        texts.append(("상관없어!", 300, 485, int(64 * k2), (40, 40, 50), 0, 0, 1, False))
    return texts


def scene_soldout(ctx, u, p, ln, time):
    bg_burst(ctx, (0.86, 0.92, 0.99), time)
    ctx.save(); ctx.translate(540, 980)
    C._round_rect(ctx, -330, -520, 660, 1040, 60); C._fill_stroke(ctx, (0.15, 0.15, 0.18), 1, 6)
    C._round_rect(ctx, -300, -485, 600, 970, 36); ctx.set_source_rgb(1, 1, 1); ctx.fill()
    ctx.restore()
    C.peeler(ctx, 540, 760, 1.35, 0.0)
    count = int(643 * ease(u / (ln["dur"] * 0.7)))
    texts = [(f"오늘 {count}명 구매", 540, 1150, 70, (120, 60, 200), 0, 0, 1, True),
             ("1,100원", 540, 1250, 60, (40, 40, 50), 0, 0, 1, False)]
    sc = pop((u - ln["dur"] * 0.78) / 0.3)
    if sc > 0:
        stamp_box(ctx, 540, 900, 560, 230, (0.85, 0.15, 0.15), sc * 1.0, -0.12)
        texts.append(("품절", 540, 900, int(160 * sc), (215, 40, 40), 0, 6.9, 1, False))
    return texts


def scene_comment(ctx, u, p, ln, time):
    bg_snow(ctx, time)
    rnd = random.Random(3)
    for k in range(7):
        C.potato(ctx, 120 + k * 140 + rnd.uniform(-20, 20), 1380 + rnd.uniform(-30, 40), 1.1, rnd.uniform(-0.5, 0.5), peeled=k % 2 == 0)
    C.draw_woman(ctx, 540, 1360, 1.2, eyes="happy", mouth="grin", arms="up", bob=-abs(math.sin(time * 5)) * 14,
                 held=lambda c, x, y, s: C.peeler(c, x, y - 40, 0.55, 0.4))
    k = pop((u - 1.0) / 0.45)
    texts = []
    if k > 0:
        ctx.save(); ctx.translate(540, 560); ctx.scale(k, k)
        C._round_rect(ctx, -440, -150, 880, 300, 36); C._fill_stroke(ctx, (1, 1, 1), 1, 6)
        ctx.arc(-360, -80, 36, 0, 2 * math.pi); ctx.set_source_rgb(*C.WOMAN["hat"]); ctx.fill()
        ctx.restore()
        texts += [("새해 선물이야 ♥", 560, 515, int(70 * k), (40, 40, 50), 0, 0, 1, True),
                  ("감자 많이 깎을게", 540, 610, int(56 * k), (90, 90, 100), 0, 0, 1, True),
                  ("러시아어 댓글 번역", 540, 440, int(34 * k), (120, 120, 130), 0, 0, 1, True)]
    return texts


SCENES = {"call": scene_call, "ask": scene_ask, "scam": scene_scam, "broken": scene_broken, "search": scene_search,
          "korea": scene_korea, "shipping": scene_shipping, "ten": scene_ten, "soldout": scene_soldout,
          "comment": scene_comment}


# --- text layer ----------------------------------------------------------------------
def draw_text(img, text, x, y, size, fill, stroke, angle=0, ui=False, stroke_fill=(20, 18, 20)):
    if size < 6:
        return
    f = font(size, ui)
    pad = stroke + 10
    box = ImageDraw.Draw(img).textbbox((0, 0), text, font=f, stroke_width=stroke)
    tw, th = box[2] - box[0] + pad * 2, box[3] - box[1] + pad * 2
    layer = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((tw / 2, th / 2), text, font=f, fill=fill, anchor="mm",
                               stroke_width=stroke, stroke_fill=stroke_fill)
    if angle:
        layer = layer.rotate(angle, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(layer, (int(x - layer.width / 2), int(y - layer.height / 2)))


def rich_line(img, text, cx, y, size, highlights, stroke=8):
    """One centred line with highlighted words in yellow."""
    f = font(size)
    spans, i = [], 0
    while i < len(text):
        hit = next((h for h in highlights if text.startswith(h, i)), None)
        if hit:
            spans.append((hit, YELLOW)); i += len(hit)
        else:
            if spans and spans[-1][1] == (255, 255, 255):
                spans[-1] = (spans[-1][0] + text[i], spans[-1][1])
            else:
                spans.append((text[i], (255, 255, 255)))
            i += 1
    d = ImageDraw.Draw(img)
    widths = [d.textlength(s, font=f) for s, _ in spans]
    x = cx - sum(widths) / 2
    for (s, col), w in zip(spans, widths):
        d.text((x, y), s, font=f, fill=col, anchor="lm", stroke_width=stroke, stroke_fill=(20, 18, 20))
        x += w


def fit(text, size, max_w):
    f = font(size)
    while ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(text, font=f) > max_w and size > 30:
        size -= 2; f = font(size)
    return size


def overlay(img, time):
    # title (fixed, top)
    for k, row in enumerate(SCRIPT["title"].split("\n")):
        rich_line(img, row, W / 2, 150 + k * 110, fit(row, 95, 1000), SCRIPT["title_highlights"], stroke=9)
    i, u, p = at(time)
    ln = LINES[i]
    if u <= ln["dur"] + GAP:
        rows = ln["caption"].split("\n")
        size = min(fit(r, 64, 980) for r in rows)
        for k, row in enumerate(rows):
            rich_line(img, row, W / 2, 1640 + (k - (len(rows) - 1) / 2) * 80, size, ln["hl"], stroke=7)
    draw_text(img, "실제 화제가 된 스레드 사연을 재구성한 애니메이션", W / 2, 1830, 30, (255, 255, 255, 230), 3, ui=True)


def frame(time):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    i, u, p = at(time)
    ln = LINES[i]
    # quick cross-cut: zoom-in punch on each new line
    zoom = 1 + 0.06 * (1 - ease(u / 0.25))
    ctx.translate(W / 2, H / 2); ctx.scale(zoom, zoom); ctx.translate(-W / 2, -H / 2)
    texts = SCENES[ln["scene"]](ctx, u, p, ln, time)
    surf.flush()
    arr = np.ndarray((H, W, 4), np.uint8, surf.get_data()).copy()
    img = Image.fromarray(arr[:, :, [2, 1, 0, 3]], "RGBA")
    for item in texts:
        text, x, y, size, fill, stroke, angle, _, ui = item
        cx, cy = W / 2 + (x - W / 2) * zoom, H / 2 + (y - H / 2) * zoom
        draw_text(img, text, cx, cy, int(size * zoom), fill, stroke, angle, ui=ui)
    # bottom band behind captions/source for legibility
    band = Image.new("RGBA", (W, 420), (0, 0, 0, 0))
    grad = np.linspace(0, 150, 420).astype(np.uint8)
    band.putalpha(Image.fromarray(np.repeat(grad[:, None], W, axis=1)))
    img.alpha_composite(band, (0, H - 420))
    overlay(img, time)
    return img.convert("RGB")


# --- audio -------------------------------------------------------------------------------
def build_audio(path):
    n = int(TOTAL * SR)
    mix = np.zeros(n, np.float32)
    for ln in LINES:
        a = int(ln["start"] * SR)
        mix[a:a + len(ln["audio"])] += ln["audio"] * 0.95
    # light "pop" at each line start and stamp moments (synthesised, no third-party audio)
    def blip(t0, f0=900, f1=1500, d=0.09, g=0.18):
        k = np.arange(int(d * SR)) / SR
        tone = np.sin(2 * np.pi * (f0 + (f1 - f0) * k / d) * k) * np.exp(-k * 35) * g
        a = int(t0 * SR); mix[a:a + len(tone)] += tone[:max(0, n - a)]
    stamps = {"scam": 0.35, "broken": None, "korea": 0.9, "shipping": 0.25, "soldout": None, "comment": 1.0}
    for ln in LINES:
        blip(ln["start"], 700, 1100, 0.07, 0.10)
        off = stamps.get(ln["scene"])
        if ln["scene"] == "broken":
            off = ln["dur"] * 0.55
        if ln["scene"] == "soldout":
            off = ln["dur"] * 0.78
        if off is not None:
            blip(ln["start"] + off, 400, 180, 0.18, 0.28)
    mix = np.clip(mix, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())


def write_srt(path):
    def ts(x):
        ms = int(round(x * 1000)); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    rows = [f"{k}\n{ts(ln['start'])} --> {ts(ln['start'] + ln['dur'] + GAP)}\n{ln['caption']}\n"
            for k, ln in enumerate(LINES, 1)]
    Path(path).write_text("\n".join(rows), encoding="utf-8")


def main():
    out = Path(sys.argv[1])
    if "--preview" in sys.argv:
        times = [float(x) for x in sys.argv[sys.argv.index("--preview") + 1].split(",")]
        thumbs = [frame(t).resize((270, 480)) for t in times]
        sheet = Image.new("RGB", (270 * min(8, len(thumbs)), 480 * math.ceil(len(thumbs) / 8)))
        for k, im in enumerate(thumbs):
            ImageDraw.Draw(im).text((5, 5), f"{times[k]:.1f}", fill=(255, 255, 0), font=font(26, True))
            sheet.paste(im, ((k % 8) * 270, (k // 8) * 480))
        out.mkdir(parents=True, exist_ok=True)
        sheet.save(out / "preview.jpg", quality=85)
        print("total", round(TOTAL, 2))
        return
    out.mkdir(parents=True, exist_ok=False)
    wav = out / "narration_mix.wav"
    build_audio(wav)
    write_srt(out / "peeler_anim.srt")
    frames = int(TOTAL * FPS)
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-n", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-i", str(wav), "-map", "0:v", "-map", "1:a",
                             "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                             "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart",
                             str(out / "peeler_anim.mp4")], stdin=subprocess.PIPE)
    for k in range(frames):
        proc.stdin.write(frame(k / FPS).tobytes())
    proc.stdin.close(); proc.wait()
    print("saved", out / "peeler_anim.mp4", round(TOTAL, 2), "s")


if __name__ == "__main__":
    main()
