"""Fixed character and prop designs for the peeler story animation.

Every scene draws the characters through these functions only, so proportions,
palette and outfits stay identical across shots. Coordinates: (x, y) is the
point between the feet, s is the scale (1.0 = head radius 120 px).
"""
import math

import cairo

OUT = (0.13, 0.11, 0.12)        # outline colour
LW = 7                          # outline width at s=1

# --- Fixed palettes (character bible) -------------------------------------
MAN = {
    "skin": (1.0, 0.86, 0.74), "hair": (0.16, 0.14, 0.15),
    "top": (0.20, 0.30, 0.52), "top_dark": (0.15, 0.22, 0.40),
    "pants": (0.30, 0.30, 0.34), "cheek": (1.0, 0.62, 0.60),
}
WOMAN = {
    "skin": (1.0, 0.90, 0.82), "hair": (0.72, 0.33, 0.16), "hair_dark": (0.58, 0.25, 0.12),
    "hat": (0.24, 0.55, 0.42), "hat_dark": (0.18, 0.43, 0.33), "pom": (0.97, 0.95, 0.90),
    "coat": (0.96, 0.92, 0.84), "coat_dark": (0.86, 0.80, 0.70),
    "pants": (0.33, 0.27, 0.35), "cheek": (1.0, 0.58, 0.58), "eye": (0.25, 0.45, 0.62),
}
PEELER_RED = (0.89, 0.17, 0.16)
STEEL = (0.80, 0.83, 0.86)


def _fill_stroke(ctx, fill, s, width=None):
    ctx.set_source_rgb(*fill)
    ctx.fill_preserve()
    ctx.set_source_rgb(*OUT)
    ctx.set_line_width((width or LW) * s)
    ctx.stroke()


def _ellipse(ctx, x, y, rx, ry):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()


def _round_rect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


# --- Face parts shared by both characters ---------------------------------
def _eyes(ctx, cx, cy, s, kind, iris=None, look=0.0):
    dx = 42 * s
    for side in (-1, 1):
        ex, ey = cx + side * dx, cy
        if kind == "blink":
            ctx.move_to(ex - 16 * s, ey)
            ctx.curve_to(ex - 8 * s, ey + 8 * s, ex + 8 * s, ey + 8 * s, ex + 16 * s, ey)
            ctx.set_source_rgb(*OUT); ctx.set_line_width(6 * s); ctx.stroke()
        elif kind == "happy":
            ctx.move_to(ex - 17 * s, ey + 5 * s)
            ctx.curve_to(ex - 8 * s, ey - 12 * s, ex + 8 * s, ey - 12 * s, ex + 17 * s, ey + 5 * s)
            ctx.set_source_rgb(*OUT); ctx.set_line_width(6 * s); ctx.stroke()
        elif kind == "squint":
            ctx.move_to(ex - 16 * s, ey - 2 * s); ctx.line_to(ex + 16 * s, ey + 2 * s * side)
            ctx.set_source_rgb(*OUT); ctx.set_line_width(7 * s); ctx.stroke()
        else:
            r = (19 if kind == "wide" else 15) * s
            _ellipse(ctx, ex, ey, r * 0.85, r * 1.1)
            ctx.set_source_rgb(1, 1, 1) if kind == "wide" else ctx.set_source_rgb(*OUT)
            ctx.fill()
            if kind == "wide":
                _ellipse(ctx, ex, ey, r * 0.85, r * 1.1)
                ctx.set_source_rgb(*OUT); ctx.set_line_width(5 * s); ctx.stroke()
                ctx.arc(ex + look * 5 * s, ey, 8 * s, 0, 2 * math.pi); ctx.set_source_rgb(*OUT); ctx.fill()
            elif iris:
                ctx.arc(ex + look * 4 * s, ey + 2 * s, 8 * s, 0, 2 * math.pi); ctx.set_source_rgb(*iris); ctx.fill()
                ctx.arc(ex + look * 4 * s, ey + 2 * s, 4 * s, 0, 2 * math.pi); ctx.set_source_rgb(*OUT); ctx.fill()
            ctx.arc(ex + 5 * s, ey - 6 * s, 4.5 * s, 0, 2 * math.pi)
            ctx.set_source_rgb(1, 1, 1); ctx.fill()


def _brows(ctx, cx, cy, s, kind, color):
    dx = 42 * s
    for side in (-1, 1):
        bx, by = cx + side * dx, cy - 38 * s
        tilt = {"up": -8, "furrow": 10, "sad": -10}.get(kind, 0) * s
        lift = {"up": -10, "sad": 0}.get(kind, 0) * s
        ctx.move_to(bx - 17 * s, by + lift + (tilt if side < 0 else -tilt) * 0.5 * (-1 if kind == "sad" else 1))
        ctx.line_to(bx + 17 * s, by + lift - (tilt if side < 0 else -tilt) * 0.5 * (-1 if kind == "sad" else 1))
        ctx.set_source_rgb(*color); ctx.set_line_width(8 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()


def _mouth(ctx, cx, cy, s, kind, talk=0.0):
    y = cy + 52 * s
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if kind == "talk":
        h = (6 + 18 * talk) * s
        _ellipse(ctx, cx, y, 16 * s, h)
        _fill_stroke(ctx, (0.55, 0.16, 0.18), s, 5)
    elif kind == "open":
        _ellipse(ctx, cx, y + 4 * s, 22 * s, 24 * s)
        _fill_stroke(ctx, (0.55, 0.16, 0.18), s, 5)
        _ellipse(ctx, cx, y + 16 * s, 12 * s, 7 * s); ctx.set_source_rgb(0.95, 0.45, 0.45); ctx.fill()
    elif kind == "o":
        _ellipse(ctx, cx, y, 9 * s, 11 * s)
        _fill_stroke(ctx, (0.55, 0.16, 0.18), s, 5)
    elif kind == "flat":
        ctx.move_to(cx - 18 * s, y); ctx.line_to(cx + 18 * s, y)
        ctx.set_source_rgb(*OUT); ctx.set_line_width(6 * s); ctx.stroke()
    elif kind == "wavy":
        ctx.move_to(cx - 22 * s, y)
        for i in range(4):
            ctx.rel_curve_to(3 * s, (-7 if i % 2 == 0 else 7) * s, 8 * s, (-7 if i % 2 == 0 else 7) * s, 11 * s, 0)
        ctx.set_source_rgb(*OUT); ctx.set_line_width(5 * s); ctx.stroke()
    elif kind == "grin":
        ctx.move_to(cx - 30 * s, y - 6 * s)
        ctx.curve_to(cx - 20 * s, y + 30 * s, cx + 20 * s, y + 30 * s, cx + 30 * s, y - 6 * s)
        ctx.close_path()
        _fill_stroke(ctx, (0.55, 0.16, 0.18), s, 5)
    else:  # smile
        ctx.move_to(cx - 20 * s, y - 4 * s)
        ctx.curve_to(cx - 10 * s, y + 10 * s, cx + 10 * s, y + 10 * s, cx + 20 * s, y - 4 * s)
        ctx.set_source_rgb(*OUT); ctx.set_line_width(6 * s); ctx.stroke()


def _cheeks(ctx, cx, cy, s, color):
    for side in (-1, 1):
        _ellipse(ctx, cx + side * 70 * s, cy + 30 * s, 17 * s, 10 * s)
        ctx.set_source_rgba(*color, 0.65); ctx.fill()


def _arm(ctx, sx, sy, ex, ey, s, sleeve, skin):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(sx, sy); ctx.line_to(ex, ey)
    ctx.set_source_rgb(*OUT); ctx.set_line_width(44 * s); ctx.stroke()
    ctx.move_to(sx, sy); ctx.line_to(ex, ey)
    ctx.set_source_rgb(*sleeve); ctx.set_line_width(31 * s); ctx.stroke()
    ctx.arc(ex, ey, 19 * s, 0, 2 * math.pi)
    _fill_stroke(ctx, skin, s, 6)


ARM_POSES = {
    # (end dx, end dy) from shoulder, per side (-1 left, +1 right)
    "down": ((-30, 120), (30, 120)),
    "phone": ((-30, 120), (45, -100)),     # right hand at ear
    "hold": ((55, 70), (-55, 70)),         # both hands in front
    "up": ((-95, -120), (95, -120)),
    "point": ((-30, 120), (130, -30)),
    "hips": ((-75, 55), (75, 55)),
    "think": ((-30, 120), (-25, -60)),     # hand at chin
    "type": ((40, 45), (-40, 45)),
}


def _body(ctx, x, y, s, top, top_dark, pants, coat=False):
    # legs
    for side in (-1, 1):
        _round_rect(ctx, x + side * 30 * s - 20 * s, y - 95 * s, 40 * s, 95 * s, 14 * s)
        _fill_stroke(ctx, pants, s)
        _ellipse(ctx, x + side * 34 * s, y - 6 * s, 30 * s, 15 * s)
        _fill_stroke(ctx, OUT, s, 2)
    # torso (coat is longer, A-line)
    ctx.move_to(x - 70 * s, y - (70 if coat else 85) * s)
    ctx.curve_to(x - 68 * s, y - 170 * s, x - 55 * s, y - 230 * s, x, y - 235 * s)
    ctx.curve_to(x + 55 * s, y - 230 * s, x + 68 * s, y - 170 * s, x + 70 * s, y - (70 if coat else 85) * s)
    ctx.close_path()
    _fill_stroke(ctx, top, s)
    if coat:
        for k in range(3):
            ctx.arc(x, y - (200 - 45 * k) * s, 6 * s, 0, 2 * math.pi)
            ctx.set_source_rgb(*top_dark); ctx.fill()
    else:  # hoodie pocket + strings
        _round_rect(ctx, x - 40 * s, y - 140 * s, 80 * s, 38 * s, 10 * s)
        ctx.set_source_rgb(*top_dark); ctx.fill()
        for side in (-1, 1):
            ctx.move_to(x + side * 14 * s, y - 228 * s); ctx.line_to(x + side * 16 * s, y - 185 * s)
            ctx.set_source_rgb(0.92, 0.92, 0.92); ctx.set_line_width(5 * s); ctx.stroke()


def draw_man(ctx, x, y, s=1.0, eyes="open", brows="neutral", mouth="smile", talk=0.0,
             arms="down", look=0.0, bob=0.0, tilt=0.0, held=None):
    """Korean man, 30s: black two-block hair, navy hoodie. held(ctx, x, y, s) draws a prop in the right hand."""
    P = MAN
    y = y + bob
    ctx.save()
    ctx.translate(x, y); ctx.rotate(tilt); ctx.translate(-x, -y)
    _body(ctx, x, y, s, P["top"], P["top_dark"], P["pants"])
    shoulder_y = y - 205 * s
    (lx, ly), (rx, ry) = ARM_POSES[arms]
    _arm(ctx, x - 55 * s, shoulder_y, x - 55 * s + lx * s, shoulder_y + ly * s, s, P["top"], P["skin"])
    hx, hy = x + 55 * s + rx * s, shoulder_y + ry * s
    hc = y - 235 * s - 105 * s  # head centre
    # head
    _ellipse(ctx, x, hc, 120 * s, 112 * s)
    _fill_stroke(ctx, P["skin"], s)
    for side in (-1, 1):  # ears
        _ellipse(ctx, x + side * 118 * s, hc + 10 * s, 18 * s, 24 * s)
        _fill_stroke(ctx, P["skin"], s, 5)
    # hair: rounded cap with a side fringe
    ctx.move_to(x - 128 * s, hc + 15 * s)
    ctx.curve_to(x - 140 * s, hc - 165 * s, x + 140 * s, hc - 170 * s, x + 128 * s, hc + 15 * s)
    ctx.curve_to(x + 112 * s, hc - 25 * s, x + 75 * s, hc - 45 * s, x + 35 * s, hc - 40 * s)
    ctx.curve_to(x + 10 * s, hc - 20 * s, x - 30 * s, hc - 25 * s, x - 45 * s, hc - 45 * s)
    ctx.curve_to(x - 80 * s, hc - 40 * s, x - 115 * s, hc - 20 * s, x - 128 * s, hc + 15 * s)
    ctx.close_path()
    _fill_stroke(ctx, P["hair"], s)
    _cheeks(ctx, x, hc + 15 * s, s, P["cheek"])
    _brows(ctx, x, hc + 15 * s, s, brows, P["hair"])
    _eyes(ctx, x, hc + 15 * s, s, eyes, iris=None, look=look)
    _mouth(ctx, x, hc + 15 * s, s, mouth, talk)
    if held:
        held(ctx, hx, hy, s)
    _arm(ctx, x + 55 * s, shoulder_y, hx, hy, s, P["top"], P["skin"])
    ctx.restore()
    return hx, hy


def draw_woman(ctx, x, y, s=1.0, eyes="open", brows="neutral", mouth="smile", talk=0.0,
               arms="down", look=0.0, bob=0.0, tilt=0.0, held=None):
    """Woman in Russia: auburn wavy bob, green knit hat with white pom-pom, cream coat."""
    P = WOMAN
    y = y + bob
    ctx.save()
    ctx.translate(x, y); ctx.rotate(tilt); ctx.translate(-x, -y)
    hc = y - 235 * s - 105 * s
    # back hair (bob, wavy ends)
    ctx.move_to(x - 128 * s, hc - 10 * s)
    ctx.curve_to(x - 150 * s, hc + 90 * s, x - 140 * s, hc + 120 * s, x - 100 * s, hc + 135 * s)
    ctx.curve_to(x - 60 * s, hc + 150 * s, x + 60 * s, hc + 150 * s, x + 100 * s, hc + 135 * s)
    ctx.curve_to(x + 140 * s, hc + 120 * s, x + 150 * s, hc + 90 * s, x + 128 * s, hc - 10 * s)
    ctx.close_path()
    _fill_stroke(ctx, P["hair_dark"], s)
    _body(ctx, x, y, s, P["coat"], P["coat_dark"], P["pants"], coat=True)
    shoulder_y = y - 205 * s
    (lx, ly), (rx, ry) = ARM_POSES[arms]
    _arm(ctx, x - 55 * s, shoulder_y, x - 55 * s + lx * s, shoulder_y + ly * s, s, P["coat"], P["skin"])
    hx, hy = x + 55 * s + rx * s, shoulder_y + ry * s
    # scarf-like collar
    _ellipse(ctx, x, y - 232 * s, 62 * s, 20 * s)
    _fill_stroke(ctx, P["hat"], s, 5)
    # head
    _ellipse(ctx, x, hc, 118 * s, 112 * s)
    _fill_stroke(ctx, P["skin"], s)
    # front hair: side-swept fringe
    ctx.move_to(x - 122 * s, hc + 40 * s)
    ctx.curve_to(x - 125 * s, hc - 60 * s, x - 60 * s, hc - 95 * s, x + 10 * s, hc - 92 * s)
    ctx.curve_to(x + 90 * s, hc - 90 * s, x + 128 * s, hc - 40 * s, x + 122 * s, hc + 40 * s)
    ctx.curve_to(x + 100 * s, hc - 20 * s, x + 60 * s, hc - 45 * s, x + 5 * s, hc - 40 * s)
    ctx.curve_to(x - 50 * s, hc - 30 * s, x - 100 * s, hc - 10 * s, x - 122 * s, hc + 40 * s)
    ctx.close_path()
    _fill_stroke(ctx, P["hair"], s)
    # knit hat
    ctx.move_to(x - 118 * s, hc - 50 * s)
    ctx.curve_to(x - 115 * s, hc - 175 * s, x + 115 * s, hc - 175 * s, x + 118 * s, hc - 50 * s)
    ctx.close_path()
    _fill_stroke(ctx, P["hat"], s)
    _round_rect(ctx, x - 125 * s, hc - 72 * s, 250 * s, 36 * s, 16 * s)
    _fill_stroke(ctx, P["hat_dark"], s, 6)
    for k in range(-3, 4):
        ctx.move_to(x + k * 30 * s, hc - 70 * s); ctx.line_to(x + k * 30 * s, hc - 38 * s)
        ctx.set_source_rgba(*OUT, 0.35); ctx.set_line_width(3 * s); ctx.stroke()
    ctx.arc(x, hc - 165 * s, 30 * s, 0, 2 * math.pi)
    _fill_stroke(ctx, P["pom"], s, 6)
    _cheeks(ctx, x, hc + 15 * s, s, P["cheek"])
    _brows(ctx, x, hc + 15 * s, s, brows, P["hair_dark"])
    _eyes(ctx, x, hc + 15 * s, s, eyes, iris=P["eye"], look=look)
    if eyes in ("open", "wide"):  # lashes
        for side in (-1, 1):
            ctx.move_to(x + side * 58 * s, hc + 2 * s); ctx.line_to(x + side * 66 * s, hc - 6 * s)
            ctx.set_source_rgb(*OUT); ctx.set_line_width(5 * s); ctx.stroke()
    _mouth(ctx, x, hc + 15 * s, s, mouth, talk)
    if held:
        held(ctx, hx, hy, s)
    _arm(ctx, x + 55 * s, shoulder_y, hx, hy, s, P["coat"], P["skin"])
    ctx.restore()
    return hx, hy


# --- Props -----------------------------------------------------------------
def peeler(ctx, x, y, s=1.0, angle=0.0, broken=0.0, label=True):
    """Two-sided peeler: blade head on top, grater on the bottom, red handle.
    (x, y) is the grip point. broken in 0..1 splits it at the middle."""
    ctx.save()
    ctx.translate(x, y); ctx.rotate(angle)
    parts = ((-1, -broken * 30 * s, -broken * 0.35), (1, broken * 30 * s, broken * 0.35))
    for half, off, rot in parts:
        ctx.save()
        ctx.translate(0, off); ctx.rotate(rot)
        if half < 0:  # upper half: blade head + upper handle
            _round_rect(ctx, -16 * s, -120 * s, 32 * s, 122 * s, 10 * s)
            _fill_stroke(ctx, PEELER_RED, s, 5)
            ctx.move_to(-48 * s, -150 * s); ctx.line_to(48 * s, -150 * s); ctx.line_to(30 * s, -112 * s)
            ctx.line_to(-30 * s, -112 * s); ctx.close_path()
            _fill_stroke(ctx, PEELER_RED, s, 5)
            _round_rect(ctx, -40 * s, -160 * s, 80 * s, 14 * s, 5 * s)
            _fill_stroke(ctx, STEEL, s, 4)
            if label:
                _round_rect(ctx, -11 * s, -95 * s, 22 * s, 70 * s, 4 * s)
                ctx.set_source_rgb(0.98, 0.97, 0.92); ctx.fill()
        else:  # lower half: lower handle + grater head
            _round_rect(ctx, -16 * s, -2 * s, 32 * s, 95 * s, 10 * s)
            _fill_stroke(ctx, PEELER_RED, s, 5)
            _round_rect(ctx, -42 * s, 85 * s, 84 * s, 70 * s, 12 * s)
            _fill_stroke(ctx, PEELER_RED, s, 5)
            _round_rect(ctx, -32 * s, 95 * s, 64 * s, 50 * s, 6 * s)
            _fill_stroke(ctx, STEEL, s, 3)
            for r in range(2):
                for c in range(4):
                    ctx.arc(-21 * s + c * 14 * s, 108 * s + r * 22 * s, 4 * s, 0, 2 * math.pi)
                    ctx.set_source_rgb(*OUT); ctx.fill()
        ctx.restore()
    if broken > 0.2:  # crack spark
        ctx.set_source_rgba(1, 0.85, 0.2, min(1, broken))
        for k in range(6):
            a = k * math.pi / 3
            ctx.move_to(math.cos(a) * 20 * s, math.sin(a) * 20 * s)
            ctx.line_to(math.cos(a) * 55 * s * broken, math.sin(a) * 55 * s * broken)
            ctx.set_line_width(6 * s); ctx.stroke()
    ctx.restore()


def phone(ctx, x, y, s=1.0, angle=0.0, screen=(0.75, 0.88, 1.0)):
    ctx.save(); ctx.translate(x, y); ctx.rotate(angle)
    _round_rect(ctx, -32 * s, -58 * s, 64 * s, 116 * s, 12 * s)
    _fill_stroke(ctx, (0.15, 0.15, 0.18), s, 4)
    _round_rect(ctx, -25 * s, -48 * s, 50 * s, 94 * s, 6 * s)
    ctx.set_source_rgb(*screen); ctx.fill()
    ctx.restore()


def potato(ctx, x, y, s=1.0, angle=0.0, peeled=False):
    ctx.save(); ctx.translate(x, y); ctx.rotate(angle)
    ctx.move_to(-55 * s, 0)
    ctx.curve_to(-60 * s, -45 * s, 30 * s, -55 * s, 55 * s, -10 * s)
    ctx.curve_to(70 * s, 30 * s, -20 * s, 55 * s, -55 * s, 0)
    ctx.close_path()
    _fill_stroke(ctx, (0.98, 0.90, 0.60) if peeled else (0.80, 0.60, 0.35), s, 5)
    if not peeled:
        for px, py in ((-20, -10), (15, 8), (30, -18)):
            ctx.arc(px * s, py * s, 4 * s, 0, 2 * math.pi); ctx.set_source_rgba(*OUT, 0.5); ctx.fill()
    ctx.restore()


def parcel(ctx, x, y, s=1.0):
    _round_rect(ctx, x - 150 * s, y - 110 * s, 300 * s, 220 * s, 14 * s)
    _fill_stroke(ctx, (0.80, 0.62, 0.42), s)
    ctx.rectangle(x - 22 * s, y - 110 * s, 44 * s, 220 * s)
    ctx.set_source_rgb(0.92, 0.82, 0.58); ctx.fill()


def laptop(ctx, x, y, s=1.0, screen=(0.92, 0.95, 1.0)):
    _round_rect(ctx, x - 190 * s, y - 250 * s, 380 * s, 240 * s, 14 * s)
    _fill_stroke(ctx, (0.55, 0.58, 0.62), s)
    _round_rect(ctx, x - 172 * s, y - 234 * s, 344 * s, 208 * s, 6 * s)
    ctx.set_source_rgb(*screen); ctx.fill()
    ctx.move_to(x - 230 * s, y); ctx.line_to(x + 230 * s, y); ctx.line_to(x + 200 * s, y - 14 * s)
    ctx.line_to(x - 200 * s, y - 14 * s); ctx.close_path()
    _fill_stroke(ctx, (0.62, 0.65, 0.70), s, 5)
