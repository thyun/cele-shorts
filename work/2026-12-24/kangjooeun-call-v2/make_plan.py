"""Times are kang_call.mp4 seconds (original video 21:09 + t); part "h" is the hook at 0."""
import json
from pathlib import Path
HERE=Path(__file__).parent
OFF={"h":0,"a":2}
W=json.loads((HERE/"../concepts/kang_call.mp4.words.json").read_text())
# part,start,end,centre x,width,height,top
S=[("h",0,1.12,.46,.52,.67,.04),("a",8.62,11.06,.5,.46,.58,.2),("a",11.38,12.12,.5,.56,.76,.03),("a",13.5,14.56,.5,.56,.76,.03),
("a",14.84,16.2,.46,.54,.75,0),("a",32.62,35.62,.48,.56,.77,.03),("a",37.0,39.2,.53,.52,.74,.05),("a",45.86,46.94,.46,.6,.78,.03),
("a",47.6,50.6,.36,.72,.79,.03),("a",53.56,57.0,.36,.72,.79,.03),("a",61.9,62.74,.38,.76,.76,.03),("a",65.52,69.9,.38,.76,.74,.02),
("a",84.64,87.32,.38,.76,.78,.03),("a",87.52,90.2,.38,.76,.78,.03)]
S=[(k,a,round(a+int((b-a)/.04+1e-6)*.04,3),*r) for k,a,b,*r in S]
SKY=[.55,.85,1.0]
C=[("h",.02,1.08,"전화가 오는 거 있지",["전화가"],None,[.02,.4,.6,.68]),
("a",8.66,11.02,"그건 민수 선배님이 아세요?",["민수 선배님이"],None,[8.66,8.86,9.2,10.16]),
("a",11.4,12.1,"이것도 몰라",["몰라"],None,[11.42,11.75]),
("a",13.54,14.52,"얘기는 안 했어",["안 했어"],None,[13.62,13.94,14.12]),
("a",14.88,16.16,"이제 또 땀이 나네",["땀이"],None,[14.88,15.18,15.32,15.92]),
("a",32.7,35.58,"아니 지금 자기 얘기하고 있었거든?",["자기 얘기"],None,[32.7,33.03,34.0,34.4,34.95]),
("a",37.04,39.16,"근데 무섭게 지금 전화 온 거 알아?",["무섭게"],None,[37.04,37.43,38.07,38.35,38.63,38.84,38.9]),
("a",45.92,46.9,"근데 왜 전화한 거지?",[],None,[45.92,46.04,46.22,46.62]),
("a",47.7,50.56,"목소리 한번 들으려고 한 거지",["목소리"],SKY,[48.38,49.04,49.86,50.06,50.18]),
("a",53.62,56.96,"밖에서 밥 먹으려고 그러는데",["밥"],SKY,[54.75,55.69,55.91,56.33]),
("a",61.94,62.7,"뭐 먹을 거지?",[],None,[61.97,62.13,62.39]),
("a",65.6,67.38,"2만 원 안에서 먹어?",["2만 원"],SKY,[65.65,65.99,66.23,66.73]),
("a",67.41,69.8,"5만 원 안에서 먹어?",["5만 원"],SKY,[67.42,67.74,67.92,68.42]),
("a",84.68,87.28,"그러면 5만 원 안에서 먹을까?",["5만 원"],SKY,[84.69,85.31,85.6,85.77,86.97]),
("a",87.56,88.86,"그냥 가격 생각하지 말고",["가격"],None,[87.59,87.95,88.43,88.75]),
("a",88.89,90.16,"그냥 맛있는 걸로 먹어",["맛있는"],None,[89.15,89.31,89.69,89.91])]
m=lambda k,t:round(t+OFF[k],3)
U="https://www.youtube.com/watch?v=JwE4ru46TR8";T="⭐️민수 몰래 FLEX⭐️ 올해 산 명품 싹 다 공개! (샤넬, 에르메스, 버버리, 베라왕)"
caps=[];sty=[]
for k,a,b,t,h,c,w in C:
    b=min(b,next(e for q,x,e,*_ in S if q==k and x<=a<e)-.01)
    caps.append([m(k,a),m(k,b),t]);s={"word_times":[m(k,x) for x in w]}
    assert len(w)==len(t.split()),t
    if h:s["highlights"]=h
    if c:s["color"]=c
    sty.append(s)
p={"source_url":U,"source_title":T,"references":[{"url":U,"title":T,"channel":"깡주은","format":"longform source"}],
"permission":{"status":"미확인(정책상 진행)","license":"YouTube 표준 라이선스","reuse_ban_text":"설명란에 재사용 금지 문구 없음(2026-12-24 확인)","broadcaster":"지상파 아님(개인 채널)","policy":"AGENTS.md 2026-12-10 원본 선택 정책","independently_verified":False},
"production":{"speed":1.2,"source_map":{"a":{"original_start":1269,"joined_at":2}},"hook":"원본 21:39~21:41 전화기를 든 화면에 바로 앞(21:38) 대사를 얹음. 같은 순간. 앞의 '유성이 아빠'는 작게 말해 들리지 않아 뺌",
"timing_basis":"whisperX 단어 시각 + 무음 측정. 청취하지 않음","caption_text_basis":"원본 화면 자막 우선. '아니 그냥 저기', '아니 내가 지금 이제'는 자막에서 생략",
"products":"베라왕 귀걸이(원본 화면 표기, 모델 미확인)","sponsorship":"오메가3유산균 광고 구간(13:15~16:44) 미사용","narration_decision":"넣지 않음"},
"shorts":[{"id":"s1_call","content_format":"이야기형","title":"남편 몰래 산 명품 꺼내자\n최민수한테 전화가 왔다","title_highlights":["전화가 왔다"],"title_names":["최민수"],"highlight_color":[1.0,.55,.35],
"upload_title":"강주은이 남편 몰래 산 명품을 꺼낸 순간 최민수한테 전화가 왔다","source":"깡주은",
"segments":[[m(k,a),m(k,b),x] for k,a,b,x,*_ in S],"segment_crops":[{"width":w,"height":h,"top":t} for *_,w,h,t in S],
"captions":caps,"caption_styles":sty,"caption_animation":"typewriter","layout":"center","boundary_snap":False,
"viewer_question":"몰래 산 걸 들켰나, 남편은 왜 전화했나","payoff":"최민수는 밥값을 2만 원에 맞출지 5만 원에 맞출지 물음","evidence":["21:17~21:25","21:38~21:41","21:54~22:06","22:14~22:18","22:33~22:39"],
"order_change":"전화가 온 순간(21:38)을 맨 앞에 두고 직전 대화(21:17)로 돌아간 뒤 통화를 원래 순서로 이음. 사이 대화 일부 생략"}]}
(HERE/"plan.json").write_text(json.dumps(p,ensure_ascii=False,indent=2)+"\n")
print(sum(b-a for _,a,b,*_ in S)/1.2)
