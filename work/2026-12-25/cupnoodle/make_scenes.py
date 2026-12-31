"""컵라면 편 장면. 직접 그린 도형을 PIL로 움직여 0.mp4~7.mp4로 만든다. python make_scenes.py 길이1 ... 길이8"""
import math, random, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W, H, S, FPS = 1080, 1000, 2, 30
RED, DARK, BG, TABLE = "#d9412f", "#b93222", "#dfeaf0", "#c5d5de"
FONT = "/System/Library/Fonts/AppleSDGothicNeo.ttc"


def ease(t, a, b):
    t = min(1, max(0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def new(bg=BG, table=True):
    im = Image.new("RGBA", (W * S, H * S), bg)
    if table:
        ImageDraw.Draw(im).rectangle([0, 885 * S, W * S, H * S], fill=TABLE)
    return im


def sprite(w, h):
    return Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))


def cup(full=True):
    """단면 컵 660x780. 위가 넓고 아래가 좁다. 기준: 중심 x=330, 바닥 y=765."""
    im = sprite(660, 780); d = ImageDraw.Draw(im)
    p = lambda pts: [(x * S, y * S) for x, y in pts]
    d.polygon(p([(25, 30), (139, 765), (521, 765), (635, 30)]), fill="white")
    d.polygon(p([(25, 30), (139, 765), (521, 765), (635, 30), (599, 30), (490, 730), (170, 730), (61, 30)]), fill=RED)
    for x in (8, 582):
        d.rounded_rectangle([x * S, 12 * S, (x + 70) * S, 44 * S], 14 * S, fill=DARK)
    return im


def outside():
    """겉에서 본 컵(거꾸로 씌우는 장면용)."""
    im = sprite(660, 780); d = ImageDraw.Draw(im)
    p = lambda pts: [(x * S, y * S) for x, y in pts]
    d.polygon(p([(25, 30), (139, 765), (521, 765), (635, 30)]), fill=RED)
    d.polygon(p([(65, 290), (102, 530), (558, 530), (595, 290)]), fill="white")
    d.rounded_rectangle([8 * S, 12 * S, 652 * S, 44 * S], 16 * S, fill=DARK)
    return im


def noodle(top, bottom, rows, pitch=27):
    """튀긴 면 덩어리. 위 폭 top, 아래 폭 bottom."""
    w, h = max(top, bottom) + 40, rows * pitch + 50
    im = sprite(w, h); d = ImageDraw.Draw(im)
    for r in range(rows):
        width = top + (bottom - top) * r / max(1, rows - 1)
        x0, y = (w - width) / 2, 28 + r * pitch
        n = max(5, round(width / 36))
        pts = [((x0 + width * i / 200) * S, (y + 13 * math.sin(i / 200 * n * math.pi)) * S) for i in range(201)]
        for size, color in ((25, "#b97a1e"), (18, "#f6cf6b" if r % 2 == 0 else "#f2c255")):
            for x, yy in pts:
                q = size * S / 2
                d.ellipse([x - q, yy - q, x + q, yy + q], fill=color)
    return im


def put(im, spr, cx, cy, angle=0):
    if angle:
        spr = spr.rotate(angle, resample=Image.BICUBIC, expand=True)
    im.paste(spr, (round(cx * S - spr.width / 2), round(cy * S - spr.height / 2)), spr)


def shadow(im, cx=540, w=540):
    ImageDraw.Draw(im).ellipse([(cx - w / 2) * S, 872 * S, (cx + w / 2) * S, 914 * S], fill="#a9bcc7")


def text(im, s, cx, cy, size, color=RED):
    ImageDraw.Draw(im).text((cx * S, cy * S), s, font=ImageFont.truetype(FONT, size * S, index=6), anchor="mm", fill=color)


CUP_Y = 885 - 765 + 390  # 컵 그림 중심
FIT = dict(top=470, bottom=372, rows=12)


def dashed(im, x0, y0, x1, y1):
    d = ImageDraw.Draw(im)
    for a, b, horizontal in ((x0, x1, True), (y0, y1, False)):
        k = a
        while k < b:
            for edge in ((y0, y1) if horizontal else (x0, x1)):
                x, y = (k, edge) if horizontal else (edge, k)
                d.ellipse([(x - 5) * S, (y - 5) * S, (x + 5) * S, (y + 5) * S], fill=RED)
            k += 24


def s0(t, n, a):  # 자른 단면, 빈 바닥 강조
    im = new(); shadow(im); put(im, a["cup"], 540, CUP_Y); put(im, a["fit"], 540, 508 + 5 * math.sin(t * 3))
    dashed(im, 398, 712, 682, 834)
    k = 1 + .06 * math.sin(t * 5)
    text(im, "텅 빔", 540, 774, round(66 * k)); return im


def s1(t, n, a):  # 작은 면이 흔들려 부서진다
    im = new(); shake = ease(t, .9, 1.4)
    dx = 38 * math.sin(t * 17) * shake
    shadow(im, 540 + dx); put(im, a["cup"], 540 + dx, CUP_Y)
    broken = ease(t, n * .55, n * .75)
    y = -140 + (745 + 140) * ease(t, 0, .8) - 25 * abs(math.sin(t * 13)) * shake
    lag = 62 * math.sin(t * 17 - 1.2) * shake * .8
    if broken < .5:
        put(im, a["small"], 540 + dx + lag, y, 9 * math.sin(t * 14) * shake)
    else:
        for i, (ox, oy, ang) in enumerate(((-92, 66, 25), (6, 72, -12), (96, 64, 40), (-45, 8, -35), (52, 2, 15))):
            put(im, a["bit"], 540 + dx + ox + lag * .3, 710 + oy - 10 * abs(math.sin(t * 13 + i)), ang + 8 * math.sin(t * 15 + i))
    return im


def s2(t, n, a):  # 큰 면이 중간에 낀다
    im = new(); shadow(im); put(im, a["cup"], 540, CUP_Y)
    k = ease(t, .1, .9); put(im, a["fit"], 540, -220 + (508 + 220) * k)
    if t > n * .5:
        d = ImageDraw.Draw(im); p = ease(t, n * .5, n * .7)
        for sgn in (-1, 1):
            x = 540 + sgn * (250 + 165 * 1); tip = 540 + sgn * (300 - 18 * p + 6 * math.sin(t * 7))
            d.line([(x * S, 510 * S), (tip * S, 510 * S)], fill="#2f3a45", width=20 * S)
            d.polygon([((tip - sgn * 34) * S, 510 * S), ((tip + sgn * 10) * S, 474 * S), ((tip + sgn * 10) * S, 546 * S)], fill="#2f3a45")
    return im


def s3(t, n, a):  # 넣을 때마다 기울고 뒤집힌다
    im = new(); shadow(im); put(im, a["cup"], 540, CUP_Y)
    half = n / 2; u = (t % half) / half; first = t < half
    ang = (32 if first else -175) * ease(u, .25, .7)
    put(im, a["fit"], 540 + (18 if first else -10) * ease(u, .25, .7), -210 + 545 * ease(u, 0, .5), ang)
    if u > .7:
        text(im, "×", 890, 250, 190)
    return im


def person(im, cx, cy, eyes=True, think=False):
    d = ImageDraw.Draw(im); e = lambda x0, y0, x1, y1, f: d.ellipse([(cx + x0) * S, (cy + y0) * S, (cx + x1) * S, (cy + y1) * S], fill=f)
    e(-118, -128, 118, 60, "#33302e"); e(-105, -98, 105, 122, "#f3c9a3")
    for x in (-42, 42):
        if eyes:
            e(x - 10, -8, x + 10, 14, "#2b2725")
        else:
            d.arc([(cx + x - 18) * S, (cy - 10) * S, (cx + x + 18) * S, (cy + 16) * S], 20, 160, fill="#2b2725", width=7 * S)
    d.line([((cx - 24) * S, (cy + 66) * S), ((cx + 24) * S, (cy + 66) * S)], fill="#a5533c", width=8 * S)


def s4(t, n, a):  # 온종일 같은 생각
    night = ease((t % 1.6), .7, .9)
    bg = tuple(round(x + (y - x) * night) for x, y in zip((223, 234, 240), (43, 54, 84)))
    im = new(bg + (255,), False); d = ImageDraw.Draw(im)
    d.ellipse([110 * S, 90 * S, 230 * S, 210 * S], fill="#f5b83d" if night < .5 else "#f4ecc6")
    if night >= .5:
        d.ellipse([145 * S, 75 * S, 255 * S, 185 * S], fill=bg)
    d.rounded_rectangle([340 * S, 745 * S, 740 * S, 1100 * S], 120 * S, fill="#4b6a88"); person(im, 540, 690)
    for x, y, r in ((680, 545, 16), (718, 500, 25)):
        d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill="white")
    d.ellipse([430 * S, 70 * S, 1010 * S, 480 * S], fill="white")
    put(im, a["cup_s"], 640, 285, 0); put(im, a["fit_s"], 850, 275, 14 * math.sin(t * 6)); return im


def s5(t, n, a):  # 누웠는데 천장이 돈다
    im = Image.new("RGBA", (W * S, H * S), "#2b3654"); room = sprite(1500, 1500); d = ImageDraw.Draw(room)
    d.rectangle([0, 0, 1500 * S, 1500 * S], fill="#35426a")
    for i in range(0, 1500, 150):
        d.line([(i * S, 0), (i * S, 1500 * S)], fill="#4a5985", width=6 * S); d.line([(0, i * S), (1500 * S, i * S)], fill="#4a5985", width=6 * S)
    d.ellipse([620 * S, 620 * S, 880 * S, 880 * S], fill="#f7e3a1"); d.ellipse([680 * S, 680 * S, 820 * S, 820 * S], fill="#fff7dc")
    put(im, room, 540, 330, 180 * ease(t, n * .42, n * .95))
    d = ImageDraw.Draw(im); d.rectangle([0, 640 * S, W * S, H * S], fill="#6f4a33")
    d.rounded_rectangle([250 * S, 640 * S, 830 * S, 880 * S], 60 * S, fill="#f4f1ea"); person(im, 540, 745, eyes=t > n * .42)
    d.rounded_rectangle([130 * S, 850 * S, 950 * S, 1100 * S], 70 * S, fill="#c9563c"); d.rectangle([130 * S, 905 * S, 950 * S, 930 * S], fill="#e98a6d"); return im


def s6(t, n, a):  # 면을 넣는 방법에 X
    im = new(); shadow(im); put(im, a["cup"], 540, CUP_Y); put(im, a["fit"], 540, 40 + 20 * math.sin(t * 4))
    k = ease(t, n * .6, n * .72)
    if k:
        d = ImageDraw.Draw(im); r = 270 * k
        for sgn in (-1, 1):
            d.line([((540 - r) * S, (480 - sgn * r) * S), ((540 + r) * S, (480 + sgn * r) * S)], fill=RED, width=46 * S)
    return im


def s7(t, n, a):  # 면 위에 컵을 씌우고 뒤집는다
    n = min(n, 2.4)  # 남는 시간은 결과 화면을 보여 준다
    im = new(); lid = ease(t, .25, n * .42); turn = ease(t, n * .52, n * .8)
    shadow(im)
    if turn == 0:  # 받침 위의 면에 컵이 내려온다
        ImageDraw.Draw(im).rounded_rectangle([400 * S, 680 * S, 680 * S, 890 * S], 14 * S, fill="#8fa3af")
        put(im, a["flip"], 540, 509); put(im, a["cup_cut"], 540, -420 + (507 + 420) * lid, 180)
    else:
        group = sprite(900, 900); put(group, a["flip"], 450, 452); put(group, a["cup_cut"], 450, 450, 180)
        put(im, group, 540, 507 + 3 * turn - 60 * math.sin(math.pi * turn), 180 * turn)
        if turn >= 1:
            text(im, "쏙!", 540, 70, 100)
    return im


SCENES = (s0, s1, s2, s3, s4, s5, s6, s7)


def assets():
    hollow = cup(); px = ImageDraw.Draw(hollow)  # 흰 속을 비운 단면: 면 위에 겹쳐도 보인다
    px.polygon([(x * S, y * S) for x, y in ((62, 30), (171, 729), (489, 729), (598, 30))], fill=(255, 255, 255, 0))
    c, f = cup(), noodle(**FIT)
    small = lambda im, k: im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    return {"cup": c, "cup_cut": hollow, "fit": f, "flip": f.rotate(180), "small": noodle(230, 220, 5), "bit": noodle(88, 80, 2),
            "cup_s": small(c, .4), "fit_s": small(f, .4)}


def render(job):
    i, seconds = job; a = assets(); frames = math.ceil((seconds + .2) * FPS)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-threads", "2", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", str(HERE / f"{i}.mp4")], stdin=subprocess.PIPE)
    for k in range(frames):
        p.stdin.write(SCENES[i](k / FPS, seconds, a).convert("RGB").resize((W, H), Image.BOX).tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError(i)


if __name__ == "__main__":
    lengths = [float(x) for x in sys.argv[1:]]
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(render, enumerate(lengths)))
