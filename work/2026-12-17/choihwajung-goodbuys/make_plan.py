import json
C={"width":0.416,"height":0.74,"top":0.0}
def caps(lst):
    out=[];sty=[]
    for a,b,t,w,h in lst:
        out.append([a,b,t]);s={"word_times":w}
        if h: s["highlights"]=h
        sty.append(s)
    return out,sty
src="https://www.youtube.com/watch?v=kJoyULMviXc";title="최화정 돈 값 제대로 하는 2026년 잘산템 대공개(+한우 수육 비법)"
belt_segs=[[202.4,206.05,0.52],[195.6,202.35,0.5],[172.5,179.05,0.52],[212.75,218.0,0.52]]
bc,bs=caps([[202.42,203.95,"내일 우리가 1시에 모여서 촬영하니까",[202.42,202.7,203.0,203.4,203.7],None],
 [204.0,206.0,"새벽 배송밖에 없잖아",[204.6,205.0,205.4],["배송밖에"]],
 [195.6,196.85,"왜냐하면 그때 그 원피스를",[195.6,196.0,196.3,196.4],None],
 [196.9,199.0,"한 번도 벨트를 하고 입은 적이 없었어",[196.9,197.2,197.5,197.9,198.1,198.3,198.5],["없었어"]],
 [199.6,200.35,"그때 내가 이렇게 보니까",[199.6,199.8,200.0,200.2],None],
 [200.4,202.1,"벨트를 하면 이쁠 거 같은 거야",[200.4,200.9,201.1,201.4,201.5,201.7],["이쁠"]],
 [172.7,175.0,"옛날에는 이런 벨트 같은 건",[172.7,174.1,174.3,174.7,174.9],None],
 [175.1,177.9,"좋은 걸 해야 된다는 그런 게 있었잖아",[175.1,175.5,175.6,175.8,176.8,177.3,177.4],["좋은"]],
 [178.4,179.05,"요즘은 옛말이야",[178.4,178.7],["옛말이야"]],
 [212.8,214.3,"여기 벨트가 되게 좋더라고",[213.0,213.2,213.7,213.9],None],
 [215.1,216.4,"세일해서 18,000원 샀나?",[215.1,215.5,215.9],["18,000원"]],
 [217.3,217.95,"아주 훌륭해요",[217.3,217.5],["훌륭해요"]]])
hs_segs=[[340.42,342.35,0.33],[316.2,318.4,0.45],[323.3,325.7,0.55],[325.7,327.3,0.6],[327.3,329.8,0.79],[329.8,332.0,0.5],[332.0,334.3,0.5],[343.95,345.4,0.55],[345.4,347.05,0.45]]
hc,hs=caps([[340.45,342.3,"이걸로 하면 뭐 3~4시간 막 떠들어",[340.5,340.8,341.05,341.3,341.65,341.8],["3~4시간"]],
 [316.3,318.35,"아, 나 전화기 하나 샀는데 보여 줄게",[316.3,316.8,316.9,317.4,317.6,318.0,318.2],["전화기"]],
 [323.35,324.5,"내가 전화할 때",[323.35,323.6,324.0],None],
 [325.8,326.7,"이게 힘들어",[325.8,326.0],["힘들어"]],
 [327.4,329.7,"이렇게 하면서 하면 너무 좋단 말이야",[327.4,327.6,328.1,328.5,328.7,329.0],["좋단"]],
 [329.9,331.5,"여기 볼륨도 다 있어",[329.9,330.1,330.6,330.7],["볼륨도"]],
 [332.1,334.2,"볼륨도 높이고 다 되는 거야",[332.1,332.5,333.5,333.6,333.9],None],
 [344.1,345.35,"다음 주 화요일 촬영하자고?",[344.1,344.3,344.4,344.7],None],
 [346.1,347.0,"난 먹으러 가면 좋지",[346.1,346.2,346.6,346.8],["먹으러"]]])
st=json.load(open('work/2026-12-17/choihwajung-goodbuys/stage1.json'))
cand={c['id']:c for c in st['candidates']}
plan={"source_url":src,"source_title":title,
 "references":[{"url":src,"title":title,"channel":"안녕하세요 최화정이에요","format":"longform source"}],
 "permission":dict(st['permission'],independently_verified=False),
 "production":{"stage1":"work/2026-12-17/choihwajung-goodbuys/stage1.json (사용자 2026-12-17 s1_belt·s2_handset 승인)","speed":1.2,
  "timing_basis":"YouTube 자동 자막 단어 시각 + 50ms 음량 + ffmpeg 장면 전환(임계 0.2) + 스틸. 실제 청취하지 않음",
  "caption_text_basis":"자동 자막과 원본 편집 자막(스틸) 대조. 벨트 훅은 원본 자막 '새벽 배송밖에 없잖아'(자동 자막 '새벽 2시 뿐이'), 수화기 '세 네 시간'은 원본 자막대로 '3~4시간'. 수화기 323.3~324.6의 자동 자막 '좋아요'는 원본 자막에 없어 뺌",
  "burned_subtitle_handling":"원본 하단 흰 자막·컬러 편집 자막(약 0.78~0.95)을 정사각형 크롭(너비 0.416·높이 0.74·top 0)으로 제외",
  "excluded":"라비킷 세제 유료 광고 구간, 2:48~2:51 공항 패션 기사 캡처, 3:40 '남대문 벨트 장사' 편집 컷, 5:20 스태프 컷",
  "narration_decision":"넣지 않음",
  "layout_reason":"두 장면 모두 거실·전신 와이드 컷이 많아 전체 화면이면 인물이 작음. 원본 하단 편집 자막이 거의 모든 컷에 있어 정사각형 크롭으로 빼기 쉬움"},
 "shorts":[]}
for cid,segs,cp,sty,title_,hl,col,up in [("s1_belt",belt_segs,bc,bs,"최화정이 촬영 전날\n새벽에 급히 산 것",["새벽에"],[1.0,0.45,0.45],None),("s2_handset",hs_segs,hc,hs,"최화정이 서너 시간\n수다 떠는 비결",["서너"],[1.0,0.62,0.72],None)]:
    c=cand[cid]
    plan["shorts"].append({"id":cid,"content_format":c["content_format"],"title":title_,"title_highlights":hl,"highlight_color":col,
     "upload_title":c["selected_upload_title"],"source":"안녕하세요 최화정이에요","segments":segs,"segment_crops":[C]*len(segs),
     "captions":cp,"caption_styles":sty,"caption_animation":"typewriter","viewer_question":c["viewer_question"],"payoff":c["payoff"],
     "evidence":c["evidence"],"order_change":c["order_change"],"layout":"center"})
json.dump(plan,open('work/2026-12-17/choihwajung-goodbuys/plan.json','w'),ensure_ascii=False,indent=2)
for s in plan['shorts']: print(s['id'],round(sum(b-a for a,b,_ in s['segments'])/1.2,1))
