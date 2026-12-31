"""Times are face.mp4 seconds (original 19:00 = 0); part h is the 2s hook (see make_long.sh)."""
import json
from pathlib import Path
KIM=[.55,.85,1.0]; OFF={"h":0,"a":2-24}
U="https://www.youtube.com/watch?v=IHAi_h1OxYo"; T="한가인이 남장 메이크업하고 도플갱어 김동준 만나러가면 벌어지는 일 (+ Face ID 재도전)"
# part,start,end,centre x,width,height,top
S=[("h",0,1.34,.34,.58,.8,.03),("a",28.08,29.55,.5,.52,.72,.1),("a",33.1,34.1,.5,.68,.56,.14),
("a",41.7,44.12,.5,.52,.74,.08),("a",49.56,51.64,.5,.62,.8,.02),("a",52.93,54.6,.66,.62,.8,0),
("a",60.95,61.97,.4,.6,.8,.02),("a",68.42,69.42,.5,.5,.74,.08),("a",72.5,74.2,.46,.54,.76,.04),("a",77.03,77.8,.38,.58,.8,.03),
("a",85.9,87.95,.65,.52,.8,.03),("a",89.62,91.62,.5,.62,.7,.02),("a",92.86,94.13,.52,.54,.66,.1),("a",94.17,97.7,.5,.52,.78,.05)]
C=[("h",0,1.32,"왜 페이스 아이디가 안 됐냐고",["페이스 아이디"],KIM,[.05,.15,.39,.97,1.11]),
("a",28.1,29.5,"사람들이 다들 불만이 되게 많았어요",["불만"],KIM,[28.13,28.46,28.58,28.9,29.08]),
("a",33.12,34.05,"안 열리네? 안 열려?",[],None,[33.16,33.29,33.73,33.87]),
("a",41.72,42.8,"머리 모양이 비슷하면",["머리 모양"],KIM,[41.79,41.92,42.22]),
("a",42.88,44.1,"그래도 된다는 말이 있어",[],KIM,[42.94,43.18,43.64,43.9]),
("a",49.58,51.6,"진짜 이게 안 돼야 정상이야",["정상"],None,[49.61,50.19,50.51,50.75,51.03]),
("a",52.95,54.56,"동준님 얼굴을 인식하고",["얼굴"],None,[52.98,53.45,54.0]),
("a",61.34,61.94,"어, 열려요",["열려요"],KIM,[61.36,61.55]),
("a",68.46,69.36,"안 되는 거 아니야?",[],None,[68.5,68.71,68.88,68.95]),
("a",73.5,74.17,"안 열려",["안 열려"],None,[73.55,73.7]),
("a",77.05,77.78,"전 열리거든요 지금",["전 열리거든요"],KIM,[77.06,77.2,77.58]),
("a",87.0,87.9,"열어줄래?",[],None,[87.1]),
("a",90.02,90.62,"안 돼",[],None,[90.07,90.27]),
("a",90.68,91.58,"확실하게 안 돼",["확실하게"],None,[90.73,91.29,91.4]),
("a",92.88,94.1,"안 되는 건 안 되는 거예요",[],KIM,[92.9,92.95,93.14,93.33,93.45,93.77]),
("a",94.19,95.3,"머리도 똑같이 했고요",["똑같이"],None,[94.2,94.54,94.9]),
("a",95.5,97.4,"다 했는데 확실하게 안 됩니다",["안 됩니다"],None,[95.57,95.71,96.21,96.62,96.75])]
m=lambda k,t:round(t+OFF[k],3)
S=[(k,a,round(a+int((b-a)*30+1e-6)/30,3),*r) for k,a,b,*r in S]
caps,sty=[],[]
for k,a,b,t,h,c,w in C:
    b=min(b,next(e for q,x,e,*_ in S if q==k and x<=a<e)-.01); assert len(w)==len(t.split()),t
    caps.append([m(k,a),m(k,b),t]); s={"word_times":[m(k,x) for x in w]}
    if h:s["highlights"]=h
    if c:s["color"]=c
    sty.append(s)
plan={"source_url":U,"source_title":T,"references":[{"url":U,"title":T,"channel":"자유부인 한가인","format":"longform source"}],
"permission":{"status":"미확인(정책상 진행)","license":"YouTube 표준 라이선스","reuse_ban_text":"설명란에 재사용 금지 문구 없음(2026-12-29 확인)","broadcaster":"지상파 아님(개인 채널)","policy":"AGENTS.md 2026-12-10 원본 선택 정책","independently_verified":False},
"production":{"speed":1.2,"source_map":{"a":{"original_start":1164,"joined_at":2}},"timing_basis":"whisperX 단어 시각 + 음량 측정. 청취하지 않음","hook":"원본 20:16 두 사람이 휴대폰을 보는 화면에 약 49초 앞(19:27)의 김동준 음성을 얹음. '어 됐다'는 한가인이 연 것으로 오해될 수 있어 쓰지 않음","caption_text_basis":"원본 화면 자막과 음성 인식 대조","products":"휴대폰(기종 미확인)","sponsorship":"설명란 협찬 표기 없음","narration_decision":"넣지 않음(원본 대사만으로 이어짐)"},
"shorts":[{"id":"s1_faceid","content_format":"이야기형","title":"김동준 얼굴로 잠근 휴대폰\n남장한 한가인이 보면 열릴까","title_highlights":["열릴까"],"title_names":["김동준","한가인"],"highlight_color":[1.0,.55,.35],
"upload_title":"김동준 얼굴로 잠근 휴대폰, 똑같이 분장한 한가인이 열어 봤다","source":"자유부인 한가인","viewer_question":"한가인 얼굴로 김동준의 Face ID가 열릴까","payoff":"두 번 시도해도 열리지 않음",
"evidence":["19:26~19:29","19:33~19:34","19:41~19:44","19:49~19:54","20:01~20:02","20:08~20:09","20:12~20:14","20:17","20:26~20:28","20:29~20:37"],"order_change":"맨 앞 화면(20:16)과 음성(19:27)만 앞당김. 나머지는 원본 순서이며 사이를 줄임",
"segments":[[m(k,a),m(k,b),x] for k,a,b,x,*_ in S],"segment_crops":[{"width":w,"height":h,"top":t} for *_,w,h,t in S],"captions":caps,"caption_styles":sty,"caption_animation":"typewriter","layout":"center","boundary_snap":False}]}
Path(__file__).with_name("plan.json").write_text(json.dumps(plan,ensure_ascii=False,indent=2)+"\n")
print(round(sum(b-a for _,a,b,*_ in S)/1.2,1),"초")
