"""Draws the fact card and writes plan.json. Times are seconds in each clip (offsets under production.source_map)."""
import json, sys
from pathlib import Path
sys.path.insert(0, "shorts")
from PIL import Image, ImageDraw
import layout
J = Path(__file__).parent
G = layout.narration_font
im = Image.new("RGB", (1080, 1082), (246, 248, 247)); d = ImageDraw.Draw(im)
ink, teal, grey, red = (30, 40, 42), (0, 140, 135), (150, 160, 160), (205, 70, 55)
d.text((540, 95), "일반 키친타월과 비교하면", font=G(64), fill=ink, anchor="mm")
def bars(y, name, a, la, b, lb):
    d.text((80, y), name, font=G(50), fill=ink, anchor="lm")
    for k, (v, label, c) in enumerate(((a, la, grey), (b, lb, teal))):
        top = y + 45 + k * 72
        d.rounded_rectangle((80, top, 80 + 560 * v, top + 54), 12, fill=c)
        d.text((100 + 560 * v, top + 27), label, font=G(44), fill=c if c == teal else (100, 110, 110), anchor="lm")
bars(200, "한 장 크기", 1 / 1.5, "일반", 1, "약 1.5배")
bars(455, "두께", .120 / .153, "평균 0.120mm", 1, "0.153mm")
d.text((80, 715), "물 흡수", font=G(50), fill=ink, anchor="lm"); d.text((300, 715), "제 무게의 12배", font=G(54), fill=teal, anchor="lm")
d.rounded_rectangle((80, 780, 1000, 890), 20, fill=(252, 233, 229))
d.text((540, 835), "단점: 먼지가 많고 부피가 큼", font=G(52), fill=red, anchor="mm")
d.rectangle((0, 940, 1080, 1082), fill=(24, 58, 60))  # dark strip under the narration line
im.save(J / "assets/compare.png")

segs, crops, caps, styles = [], [], [], []
def seg(k, a, b, cx, h, top=0):
    t = (lambda v: f"{k}:{v}") if k else (lambda v: v)
    segs.append([t(a), t(b), cx]); crops.append({"height": h, "top": top})
def cap(k, a, b, text, times, hi=(), color=None):
    t = (lambda v: f"{k}:{v}") if k else (lambda v: v)
    assert len(times) == len(text.split()), text
    caps.append([t(a), t(b), text]); st = {"word_times": [t(v) for v in times]}
    if hi: st["highlights"] = list(hi)
    if color: st["color"] = color
    styles.append(st)
seg("", 7.93, 9.63, .47, .74); cap("", 7.94, 9.6, "내 얼굴 이만하잖아요", [7.976, 8.116, 8.376], ["이만하잖아요"])
seg("", 9.64, 10.84, .46, .62, .14); seg("", 10.85, 11.97, .30, .74)
cap("", 9.75, 10.82, "이렇게 한 장이면", [9.757, 9.998, 10.218]); cap("", 10.95, 11.95, "한 샤워", [10.958, 11.158], ["샤워"])
seg("", 5.2, 7.6, .5, .76)
seg("b", 6.0, 8.93, .47, .74)
# This source is quiet: whisperX on the raw clip drifted by about a second. Times below come from
# YouTube's word times, the boosted audio and the pauses, which agree.
seg("b", 9.03, 10.27, .59, .86); seg("b", 10.28, 11.8, .52, .76)
cap("b", 9.05, 10.26, "한국 거는요 요렇게", [9.06, 9.34, 9.656]); cap("b", 10.4, 11.78, "얇고 이렇게 작아", [10.48, 10.93, 11.23], ["얇고", "작아"])
seg("b", 17.58, 18.94, .5, 1.0); seg("b", 18.96, 21.86, .58, .76)
cap("b", 17.6, 18.9, "두툼해", [17.7], ["두툼해"]); cap("b", 18.97, 20.2, "그래서 어쩔 수 없이", [18.98, 19.4, 19.62, 19.8])
cap("b", 20.3, 21.84, "커클랜드로 다시 돌아오는 겁니다", [20.32, 20.87, 21.1, 21.5], ["다시 돌아오는"])
seg("b", 22.5, 25.5, .5, .74)
seg("c", 8.2, 11.1, .69, .8)
seg("c", 12.84, 14.57, .5, .66, .12); seg("c", 14.59, 18.98, .5, .66, .12)
cap("c", 12.86, 14.56, "키친타월을 여기저기서 시켰는데", [12.87, 13.517, 13.978])
cap("c", 14.7, 16.5, "이건 진짜 못 봐주겠다면서", [14.738, 15.018, 15.418, 15.598], ["못 봐주겠다면서"], [1.0, .85, .55])
cap("c", 16.72, 18.95, "커클랜드 거를 시키라고 하는 거예요", [16.759, 17.719, 17.98, 18.48, 18.72])
seg("c", 24.57, 26.2, .54, .8); cap("c", 24.6, 26.15, "웬걸? 엄마 말은 다 맞아", [24.603, 25.183, 25.483, 25.723, 25.843], ["엄마 말은"])
cues = [{"start": 5.2, "end": 7.6, "text": "코스트코 키친타월인데요", "volume": 0},
        {"start": "b:6.0", "end": "b:8.93", "text": "이지혜는 쓰던 것과 비교해 봤습니다", "volume": 0},
        {"start": "b:22.5", "end": "b:25.5", "text": "흡수력은 상위권, 먼지와 부피는 단점", "volume": 0},
        {"start": "c:8.2", "end": "c:11.1", "text": "신다은은 엄마가 못 참았다는데요", "volume": 0}]
Y = "https://www.youtube.com/watch?v="
TITLES = {"a": "쟁여두는 코스트코 가성비 추천템부터 요즘 잘쓴템까지ㅣ식료품, 간식, 주방템, 건강템, 패션",
          "b": "코스트코 고인물 이지혜가 알려주는 쇼핑 목록 최초공개(+애들 음식, 뽕뽑템)"}
info = json.loads(Path("work/2026-12-31/product-scout/subs/H3XC5KAhtdE.info.json").read_text())
plan = {"source_url": Y + "kmnyWQiBglg", "source_title": TITLES["a"],
 "sources": {"b": {"file": "b.mp4", "volume": 2.6, "source": "밉지않은 관종언니", "source_url": Y + "ZGJ1HkfdRL4", "source_title": TITLES["b"]},
             "c": {"file": "c.mp4", "volume": 0.7, "source": "낭만육아 신다은", "source_url": Y + "H3XC5KAhtdE", "source_title": info["title"]}},
 "references": [],
 "permission": {"status": "미확인(정책상 진행)", "license": "YouTube 표준 라이선스 3편", "reuse_ban_text": "설명란에 재사용 금지 문구 없음(2026-12-31 확인). 화면 문구 미확인",
                "broadcaster": "지상파 아님(개인 채널)", "policy": "AGENTS.md 2026-12-10 원본 선택 정책", "independently_verified": False},
 "production": {"speed": 1.2, "source_map": {"long": "원본 0:58부터", "b": "원본 13:58부터", "c": "원본 1:16부터"},
                "timing_basis": "whisperX 단어 시각 + 무음 측정. 청취하지 않음",
                "facts": ["https://nosearch.com/contents/encyclopedia/living_etc/paper_towel/666 (2026-12-31 확인)"],
                "dropped": "가격은 넣지 않음: 후기 4만 원대, 신다은 원본(2026-02) 화면 26,490원으로 다름"},
 "shorts": [{"id": "s1_towel", "content_format": "선택 비교형", "layout": "center",
  "title": "차예련 이지혜 신다은이\n똑같이 고른 이 한 장", "title_highlights": ["이 한 장"], "title_names": ["차예련", "이지혜", "신다은"],
  "highlight_color": [1.0, .55, .35], "upload_title": "차예련 이지혜 신다은이 똑같이 고른 키친타월, 결국 이걸로 돌아온 이유",
  "source": "차장금 차예련", "viewer_question": "셋이 왜 같은 걸 골랐나", "payoff": "크고 두툼해서 돌아왔다, 엄마 말이 맞았다",
  "evidence": ["차예련 1:05~1:10", "이지혜 14:04~14:20", "신다은 1:28~1:42"],
  "order_change": "차예련 원본에서 제품 컷(1:03)을 얼굴 가리는 장면(1:06) 뒤로 옮김",
  "segments": segs, "segment_crops": crops, "captions": caps, "caption_styles": styles, "caption_animation": "typewriter",
  "narration_cues": cues, "boundary_snap": False,
  "inserts": [{"start": "b:22.5", "end": "b:25.5", "file": "assets/compare.png", "license": "직접 제작", "credit": "노써치 측정"}]}]}
(J / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n")
print(round(sum(float(str(b).split(":")[-1]) - float(str(a).split(":")[-1]) for a, b, _ in segs) / 1.2, 1), "s")
