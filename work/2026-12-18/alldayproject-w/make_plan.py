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
st=json.load(open('stage1.json'));c=st['candidates'][0]
src=st['source_url'];title=st['source_title']
segs=[[730.02,736.15,0.45],[736.15,737.75,0.3],[719.47,728.1,0.48],[739.16,740.82,0.6],[740.82,747.75,0.45]]
cp,sty=caps([
 [730.1,731.3,"너무 부러운 거예요",[730.16,730.52,730.96],["부러운"]],
 [733.3,734.6,"그래서 촬영을 하고 나서",[733.32,733.84,734.2,734.36],None],
 [734.65,736.1,"며칠 동안 매일 계속 생각을 했어요",[734.68,734.92,735.2,735.4,735.64,735.96],["며칠"]],
 [736.2,737.7,"아 나도 갖고 싶다",[736.24,736.52,737.08,737.28],["갖고"]],
 [719.5,722.1,"(영서) 그때 애니 언니가",[719.5,719.52,720.16,720.4],None],
 [722.2,725.6,"말랑이를 너무 가져가서 잘 만지고",[722.24,723.04,724.48,724.96,725.2],["가져가서"]],
 [725.95,728.05,"말랑이 너무 좋다 하면서",[726.0,726.44,726.76,727.28],None],
 [739.4,740.8,"생각을 하다가",[739.8,740.12],None],
 [740.85,742.1,"그런 말이 있잖아",[740.88,741.12,741.36],None],
 [742.15,744.7,"3일 이상 생각이 나면 사야 된다",[742.16,742.52,742.8,743.12,743.8,744.04],["3일","사야"]],
 [744.85,746.6,"그래서 며칠 전에 도착을 해 가지고",[744.88,745.32,745.52,745.72,746.08,746.24],None],
 [746.62,747.7,"바로 가지고 왔죠",[746.64,746.96,747.28],["바로"]]])
plan={"source_url":src,"source_title":title,
 "references":[{"url":src,"title":title,"channel":"W KOREA","format":"longform source"}],
 "permission":dict(st['permission'],independently_verified=False),
 "production":{"stage1":"work/2026-12-18/alldayproject-w/stage1.json (사용자 2026-12-18 '말랑이만 진행')","speed":1.2,
  "timing_basis":"YouTube 자동 자막 단어 시각 + 50ms 음량 + ffmpeg 장면 전환(임계 0.2) + 스틸. 실제 청취하지 않음",
  "caption_text_basis":"자동 자막과 원본 이름 자막(ANNIE·YOUNGSEO) 대조. '어이', '이게 그 [웃음]', '이러서' 등 군말은 자막에서 뺌",
  "burned_subtitle_handling":"원본 하단 이름 자막·큰 편집 자막(약 0.75~0.95)을 정사각형 크롭(top 0, 높이 0.74)으로 제외",
  "excluded":"영서의 '스포티파이 침착한 리스너 상' 설명(11:52~11:58), 끝의 '이름도 지어 줄 거고요… 스트레스 받을 때 추천'(12:30~)",
  "narration_decision":"넣지 않음",
  "layout_reason":"3인 테이블에서 화자가 좌우로 바뀌어 구간별 중심을 지정한 중앙 1:1 크롭"},
 "shorts":[{"id":"s1_squishy","content_format":c["content_format"],"title":"영서 말랑이가\n며칠째 생각난 애니","title_highlights":["며칠째"],
  "highlight_color":[0.45,0.8,1.0],"upload_title":c["upload_title"],"source":"W KOREA","segments":segs,"segment_crops":[C]*len(segs),
  "captions":cp,"caption_styles":sty,"caption_animation":"typewriter","viewer_question":c["viewer_question"],"payoff":c["payoff"],
  "evidence":c["evidence"],"order_change":"부러움 고백(12:10~12:17)을 맨 앞, 영서 설명(11:59~12:08)을 그 뒤, 영서 '어머머' 반응 컷(12:19)을 거쳐 '3일 규칙'(12:21~12:27)으로 끝","layout":"center"}]}
json.dump(plan,open('plan.json','w'),ensure_ascii=False,indent=2)
print(round(sum(b-a for a,b,_ in segs)/1.2,1))
