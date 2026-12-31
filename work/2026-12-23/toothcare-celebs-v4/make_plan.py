"""Four sources joined into long.mp4; times below are the ORIGINAL source seconds."""
import json
from pathlib import Path
HERE=Path(__file__).parent
OFF={"a":(445,0),"b":(596,11),"c":(219,42),"d":(1024,73)}
def m(k,t): s,o=OFF[k]; return round(t-s+o,3)
# source, start, end, crop center x, crop width
S=[("a",448.34,449.5,.5,.6),("a",446.72,447.95,.53,.6),("a",449.9,452.9,.5,.6),
("c",221.25,223.75,.45,.6),("c",230.45,232.7,.42,.6),("c",238.85,241.0,.42,.6),("c",243.45,245.85,.42,.6),("c",246.45,247.6,.42,.6),
("d",1026.55,1027.45,.47,.6),("d",1030.0,1031.66,.47,.6),("d",1031.74,1037.0,.52,.8)]
C=[("a",448.36,449.48,"이걸로 이가 닦여?",["이가 닦여?"],[448.38,448.75,449.04]),
("a",446.8,447.9,"칫솔입니다",["칫솔"],[446.88]),
("a",449.95,451.25,"여기에 이게 치약이야",["치약"],[450.0,450.56,450.88]),
("a",451.52,452.88,"어금니 하나 사이즈인데?",["어금니"],[451.6,452.04,452.32]),
("c",230.48,232.65,"치약인데 소금 맛이거든요",["소금 맛"],[230.49,231.39,231.69]),
("c",238.87,240.98,"바닷물이 잘못 입에 들어간 느낌",["바닷물"],[238.89,239.49,240.09,240.29,240.69]),
("c",243.47,245.83,"계속 써 보니까 뭔가 개운하고",[],[243.49,243.69,243.79,244.09,244.99]),
("c",246.5,247.58,"잘 닦이는 느낌",[],[246.59,246.79,247.09]),
("d",1026.57,1027.43,"어머 뭐야?",[],[1026.64,1027.04]),
("d",1030.02,1031.64,"치약 칫솔 키링이야",["키링"],[1030.04,1030.32,1030.68]),
("d",1031.76,1033.2,"근데 이걸 내가 달고 다녔더니",[],[1031.78,1031.96,1032.12,1032.28,1032.52]),
("d",1033.25,1034.72,"송은이 누나랑 숙이 누나도",["송은이","숙이"],[1033.32,1033.68,1034.08,1034.36]),
("d",1034.76,1036.12,"막 뭐냐고 막",["뭐냐고"],[1034.8,1035.0,1035.44]),
("d",1036.18,1036.98,"너무 귀엽다",[],[1036.24,1036.48])
]
# 1.2x at 30fps: whole output frames keep picture and overlays aligned.
S=[(k,a,round(a+int((b-a)/.04+1e-6)*.04,3),c,w) for k,a,b,c,w in S]
def clip(k,a,b): return min(b,next(e for q,x,e,_,_ in S if q==k and x<=a<e))
C=[(k,a,clip(k,a,b),t,h,w) for k,a,b,t,h,w in C]
N=[("c",221.27,223.73,"아사히 치약은 맛이 독특하대요")]
L=[(0,1,"안은진, 서강준"),(1,2,"치약까지 달린 일회용 칫솔"),(2,3,"안은진, 서강준"),(3,8,"트레저 아사히, 소금 치약"),(8,10,"김호영, 치약 칫솔 키링"),(10,11,"김호영, 최화정")]
labels=[[m(S[i][0],S[i][1]),m(S[i][0],S[i][2]),t,.5,LABEL_Y] for LABEL_Y in (.35,) for a,b,t in L for i in range(a,b)]
R=[("DKFbw7HSy3g","서강준 & 안은진, 10년 차 커플이면 가방 속까지 닮을까?","Harper's BAZAAR Korea","7:26~7:33"),
("50O7wyeAZ3M","아사히의 잠들기 전 뷰티 루틴이 궁금하다면?","Harper's BAZAAR Korea","3:42~4:06"),
("XQDdF7K4ux0","5분마다 대박사건 터트리는 국민남매 최화정♡김호영","안녕하세요 최화정이에요","17:06~17:20")]
u=lambda i:f"https://www.youtube.com/watch?v={i}"
p={"source_url":u(R[0][0]),"source_title":R[0][1],
"references":[{"url":u(i),"title":t,"channel":c,"format":"longform source","used_range":r} for i,t,c,r in R],
"permission":{"status":"미확인(정책상 진행)","license":"YouTube 표준 라이선스","reuse_ban_text":"세 원본 설명란에 재사용 금지 문구 없음(2026-12-23 저장된 설명 확인)","broadcaster":"지상파 아님","policy":"AGENTS.md 2026-12-10 원본 선택 정책","independently_verified":False},
"production":{"speed":1.2,"source_map":{k:{"video":R[i][0],"original_start":OFF[k][0],"joined_at":OFF[k][1]} for i,k in enumerate("acd")},
"timing_basis":"자동 자막 단어 시각 + 100ms 음량 + 0.5초 간격 스틸. 청취하지 않음",
"caption_text_basis":"원본 화면 자막 우선, 없는 곳은 자동 자막",
"products":"안은진: 콜게이트 위스프 일회용 칫솔(원본 화면 표기), 아사히: WELEDA 소금 치약(제품 표면), 김호영: 치약 칫솔 키링(브랜드 미식별)",
"narration_decision":"아사히 제품 화면에 한 줄. 음성은 CapCut에서 추가"},
"shorts":[{"id":"s1_toothcare","content_format":"선택 비교형","title":"서강준이 의심한 칫솔부터\n연예인들의 별난 양치템","title_highlights":["별난 양치템"],"title_names":["서강준"],"highlight_color":[1.0,0.55,0.35],
"upload_title":"\"이걸로 이가 닦여?\" 서강준이 의심한 칫솔부터 연예인 별난 양치템 3가지","source":"하퍼스 바자 · 안녕하세요 최화정이에요",
"segments":[[m(k,a),m(k,b),c] for k,a,b,c,_ in S],"segment_crops":[{"width":.52,"height":.676,"top":0.0} if i==1 else {"width":w,"height":.78,"top":0.0} for i,(*_,w) in enumerate(S)],
"captions":[[m(k,a),m(k,b),t] for k,a,b,t,_,_ in C],
"caption_styles":[{**({"highlights":h} if h else {}),"word_times":[m(k,x) for x in w]} for k,_,_,_,h,w in C],
"narration_cues":[{"start":m(k,a),"end":m(k,clip(k,a,b)),"text":t,"volume":.2} for k,a,b,t in N],
"visual_labels":labels,"caption_animation":"typewriter","layout":"center","boundary_snap":False,
"viewer_question":"연예인들은 어떤 별난 양치템을 쓰나","payoff":"치약까지 달린 일회용 칫솔, 바닷물 맛 치약, 송은이·김숙도 물어본 키링",
"evidence":[f"{c} {r}" for _,_,c,r in R],"order_change":"안은진 장면에서 서강준의 반응을 '칫솔입니다'보다 앞에 둠. 나머지는 각 원본 순서"}]}
(HERE/"plan.json").write_text(json.dumps(p,ensure_ascii=False,indent=2))
print(round(sum(b-a for _,a,b,_,_ in S)/1.2,1),"초")
