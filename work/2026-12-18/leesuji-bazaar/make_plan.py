import json
C={"width":0.416,"height":0.74,"top":0.0}
def caps(lst):
    out=[];sty=[]
    for a,b,t,w,h in lst:
        assert len(w)==len(t.split()),t
        out.append([a,b,t]);s={"word_times":w}
        if h: s["highlights"]=h
        sty.append(s)
    return out,sty
src="https://www.youtube.com/watch?v=NeWtst_vSx0";title="웃다가 끝나는 인사이드백 with 이수지"
segs=[[113.25,115.15,0.5],[118.45,121.97,0.58],[127.12,133.72,0.5],[133.73,135.65,0.55]]
cp,sty=caps([
 [113.3,115.1,"인성이 많이 개선되고 있어요",[113.64,114.04,114.28,114.84],["인성이"]],
 [118.5,120.15,"에고라는 내 정신을",[118.64,119.44,119.68],["에고라는"]],
 [120.18,121.95,"지배하는 나쁜 기운이 있어요",[120.2,120.76,121.48,121.88],["나쁜"]],
 [127.15,129.9,"그러니까 여러분들도 분노와 화",[127.16,127.52,128.48,129.16],["분노와"]],
 [129.95,131.0,"이런 것들 좀 내려놓으세요",[130.0,130.2,130.44,130.6],None],
 [131.05,132.7,"매니저님, 제가 이 책을 읽고 나서",[131.08,131.56,131.8,132.0,132.2,132.36],None],
 [132.72,133.68,"조금 달라진 게 있나요?",[132.75,132.95,133.15,133.28],["달라진"]],
 [133.85,135.6,"(매니저) 너무 차분해졌습니다",[133.9,134.1,134.3],["차분해졌습니다"]]])
st=json.load(open('stage1.json'));c=st['candidates'][0]
plan={"source_url":src,"source_title":title,
 "references":[{"url":src,"title":title,"channel":"Harper's BAZAAR Korea","format":"longform source"}],
 "permission":dict(st['permission'],independently_verified=False),
 "production":{"stage1":"work/2026-12-18/leesuji-bazaar/stage1.json (사용자 2026-12-18 '책 편 진행')","speed":1.2,
  "timing_basis":"YouTube 자동 자막 단어 시각 + 50ms 음량 + ffmpeg 장면 전환(임계 0.2) + 스틸. 실제 청취하지 않음",
  "caption_text_basis":"자동 자막과 원본 편집 자막(스틸) 대조. 매니저 대답 '너무 차분해졌습니다'는 원본 자막(2:14)만 근거, 음량상 매니저 목소리는 마이크에서 멀어 매우 작음(133.9~134.3 소폭 상승)",
  "burned_subtitle_handling":"원본 하단 자막·큰 편집 자막(약 0.72~0.95)을 정사각형 크롭(너비 0.416·높이 0.74·top 0)으로 제외",
  "excluded":"1:50 책 표지 클로즈업 첫 문장(제품 컷), '부당하다고 생각하는 것들이…'(2:02~2:07), 7:11 아웃트로",
  "narration_decision":"넣지 않음",
  "layout_reason":"미디엄·와이드 컷에서 인물이 가운데이고 하단·중앙 아래 원본 자막이 많아 중앙 정사각형 크롭으로 제외"},
 "shorts":[{"id":"s1_book","content_format":c["content_format"],"title":"책 한 권 읽고\n달라졌다는 이수지","title_highlights":["달라졌다는"],
  "highlight_color":[0.75,0.95,0.3],"upload_title":c["upload_title"],"source":"Harper's BAZAAR Korea","segments":segs,"segment_crops":[C]*len(segs),
  "captions":cp,"caption_styles":sty,"caption_animation":"typewriter","viewer_question":c["viewer_question"],"payoff":c["payoff"],
  "evidence":c["evidence"],"order_change":c["order_change"],"layout":"center"}]}
json.dump(plan,open('plan.json','w'),ensure_ascii=False,indent=2)
print(round(sum(b-a for a,b,_ in segs)/1.2,1))
