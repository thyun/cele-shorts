"""story 첫 화면 시안. 그림은 모두 직접 그린 도형이다. python make_cards.py"""
import json, random, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "shorts"))
import story
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
random.seed(7)


def cup():
    # 컵을 반으로 자른 단면: 위는 넓고 아래는 좁은 컵, 면은 중간에 끼어 있고 바닥은 비어 있다.
    left = lambda y: 235 + (y - 150) * 0.155
    noodles = []
    for row in range(12):
        y = 355 + row * 27
        a, b = left(y) + 52, 1080 - left(y) - 52
        n = 13
        step = (b - a) / n
        d = f"M{a:.0f} {y}" + "".join(
            f" q{step/2:.1f} {(-1)**i * 30} {step:.1f} 0" for i in range(n))
        noodles.append(f'<path d="{d}" stroke="#b97a1e" stroke-width="25"/><path d="{d}" stroke="{["#f6cf6b", "#f2c255"][row % 2]}" stroke-width="18"/>')
    bits = "".join(
        f'<rect x="{random.randint(320, 720)}" y="{random.randint(296, 322)}" width="{random.randint(24, 40)}" height="22" rx="7" fill="{c}" transform="rotate({random.randint(-14, 14)} 540 310)"/>'
        for c in ["#5a9e4b", "#e2683c", "#e9b44c", "#5a9e4b", "#c9543a", "#e2683c", "#5a9e4b"])
    return f'''<rect width="1080" height="1000" fill="#dfeaf0"/><rect y="885" width="1080" height="115" fill="#c5d5de"/>
<ellipse cx="540" cy="893" rx="270" ry="22" fill="#a9bcc7"/>
<path d="M235 150 L349 885 H731 L845 150 Z" fill="#fff"/>
<path d="M235 150 L349 885 H731 L845 150 H809 L700 850 H380 L271 150 Z" fill="#d9412f"/>
<rect x="218" y="132" width="70" height="32" rx="14" fill="#b93222"/><rect x="792" y="132" width="70" height="32" rx="14" fill="#b93222"/>
<g fill="none" stroke-linecap="round">{"".join(noodles)}</g>{bits}
<g stroke="#d9412f" stroke-width="9" fill="none" stroke-linecap="round" stroke-dasharray="4 22"><rect x="398" y="692" width="284" height="142" rx="16"/></g>
<text x="540" y="788" font-size="72" text-anchor="middle" fill="#d9412f">텅 빔</text>'''


def cutter():
    # 칼날 끝 쪽 칸이 판초콜릿 조각으로 이어진다.
    def seg(i, choc):
        x = 60 + i * 150
        if choc:
            return (f'<path d="M{x+55} 400 h150 l-55 200 h-150 Z" fill="#6b3a1e"/>'
                    f'<path d="M{x+68} 420 h112 l-43 158 h-112 Z" fill="#7f4826"/>'
                    f'<path d="M{x+68} 420 h112 l-6 20 h-94 l-32 118 -23 20 Z" fill="#9a5c33"/>')
        return (f'<path d="M{x+55} 400 h150 l-55 200 h-150 Z" fill="#c9d1d8"/>'
                f'<path d="M{x+7} 572 h150 l-7 28 h-150 Z" fill="#f4f7f9"/>'
                f'<path d="M{x+205} 400 l-55 200" stroke="#7d8992" stroke-width="7"/>')
    blade = "".join(seg(i, i < 3) for i in (2, 1)) + "".join(seg(i, False) for i in (3, 4))
    return f'''<rect width="1080" height="1000" fill="#f3e3b5"/>
<g transform="rotate(-14 540 500)"><g transform="translate(20 0)">
<ellipse cx="620" cy="690" rx="560" ry="26" fill="#dcc88f"/>
{blade}
<g transform="translate(-45 42) rotate(-13 160 500)">{seg(0, True)}</g>
<path d="M782 352 h470 v296 h-524 Z" fill="#2f3a45"/><path d="M850 440 h400 v112 h-431 Z" fill="#1c242c"/><rect x="930" y="418" width="150" height="156" rx="22" fill="#e4572e"/>
<g stroke="#a93a19" stroke-width="10"><path d="M965 440v112M1005 440v112M1045 440v112"/></g>
</g></g>'''


def bubble():
    # 벽 전체에 뽁뽁이를 바른 거실.
    dots = "".join(
        f'<circle cx="{x + (row % 2) * 44}" cy="{36 + row * 76}" r="35" fill="url(#b)" stroke="#8fb7cb" stroke-width="3"/><path d="M{x + (row % 2) * 44 - 19} {30 + row * 76} q4 -18 21 -20" stroke="#fff" stroke-width="7" fill="none" stroke-linecap="round"/>'
        for row in range(10) for x in range(0, 1130, 88))
    return f'''<defs><radialGradient id="b" cx=".38" cy=".32" r=".8"><stop offset="0" stop-color="#eef9ff"/><stop offset="1" stop-color="#a5cde0"/></radialGradient></defs>
<rect width="1080" height="1000" fill="#c6e0ec"/>{dots}
<rect y="765" width="1080" height="26" fill="#fff"/><rect y="791" width="1080" height="209" fill="#b98a5e"/>
<rect x="395" y="110" width="290" height="215" fill="#8a5a34"/><rect x="417" y="132" width="246" height="171" fill="#fbf1dc"/><path d="M417 303 l80 -96 55 60 42 -44 69 80 Z" fill="#6f9a76"/><circle cx="602" cy="180" r="21" fill="#ee9b45"/>
<rect x="215" y="500" width="650" height="240" rx="56" fill="#d9603f"/><rect x="150" y="610" width="780" height="205" rx="52" fill="#c44f30"/><rect x="262" y="590" width="272" height="125" rx="28" fill="#e97b59"/><rect x="546" y="590" width="272" height="125" rx="28" fill="#e97b59"/>
<rect x="215" y="810" width="36" height="65" fill="#5b3a22"/><rect x="829" y="810" width="36" height="65" fill="#5b3a22"/>
<path d="M985 850 V440" stroke="#4b4b4b" stroke-width="13"/><path d="M925 440 h120 l-28 -115 h-64 Z" fill="#f7d774"/><ellipse cx="985" cy="855" rx="58" ry="15" fill="#4b4b4b"/>'''


DRAW = {"1_cupnoodle": cup, "2_cutter": cutter, "3_bubblewrap": bubble}


def draw(item):
    name = item["id"]
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1000" font-family="Apple SD Gothic Neo" font-weight="800">{DRAW[name]()}</svg>'
    (HERE / f"art_{name}.html").write_text(f'<meta charset="utf-8"><style>body{{margin:0}}svg{{display:block}}</style>{svg}', encoding="utf-8")
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={profile}",
                        "--window-size=1080,1000", f"--screenshot={HERE / f'art_{name}.png'}",
                        (HERE / f"art_{name}.html").as_uri()], check=True, capture_output=True, timeout=50)
    art = Image.open(HERE / f"art_{name}.png").convert("RGBA").resize((1080, 1000))
    plan = {"source": "자료", "highlight_color": [0.88, 0.22, 0.12], **item}
    layer = HERE / f"layer_{name}.png"
    story.card(plan, {"text": item["script"][0], "credit": "직접 그린 그림"}, layer)
    base = Image.new("RGBA", (1080, 1920))
    base.paste(art, (0, story.MEDIA_Y))
    base.alpha_composite(Image.open(layer))
    layer.unlink()
    out = base.convert("RGB")
    out.save(HERE / f"card_{name}.png")
    return out.resize((540, 960), Image.LANCZOS)


items = json.loads((HERE / "concepts.json").read_text(encoding="utf-8"))
with ThreadPoolExecutor(3) as pool:
    cards = list(pool.map(draw, items))
sheet = Image.new("RGB", (560 * len(cards) - 20, 960), "#888")
for i, c in enumerate(cards):
    sheet.paste(c, (i * 560, 0))
sheet.save(HERE / "cards.png")
