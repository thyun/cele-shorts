"""Shared plan writer: S=(part,start,end,cx,w,h,top) C=(part,start,end,text,highlights,color,word_times)."""
import json
def make(here,S,C,meta,short):
    OFF={"h":0,"a":2-14,"b":10-818,"c":34-980,"d":40-1040}; m=lambda k,t:round(t+OFF[k],3)
    S=[(k,a,round(a+int((b-a)*30+1e-6)/30,3),*r) for k,a,b,*r in S]
    caps=[];sty=[]
    for k,a,b,t,h,c,w in C:
        b=min(b,next(e for q,x,e,*_ in S if q==k and x<=a<e)-.01)
        assert len(w)==len(t.split()),t
        caps.append([m(k,a),m(k,b),t]); s={"word_times":[m(k,x) for x in w]}
        if h:s["highlights"]=h
        if c:s["color"]=c
        sty.append(s)
    short.update(segments=[[m(k,a),m(k,b),x] for k,a,b,x,*_ in S],segment_crops=[{"width":w,"height":h,"top":t} for *_,w,h,t in S],captions=caps,caption_styles=sty,caption_animation="typewriter",layout="center",boundary_snap=False)
    (here/"plan.json").write_text(json.dumps({**meta,"shorts":[short]},ensure_ascii=False,indent=2)+"\n")
    print(short["id"],round(sum(b-a for _,a,b,*_ in S)/1.2,1),"초")
def meta(U,T,ch,start,**prod):
    return {"source_url":U,"source_title":T,"references":[{"url":U,"title":T,"channel":ch,"format":"longform source"}],
    "permission":{"status":"미확인(정책상 진행)","license":"YouTube 표준 라이선스","reuse_ban_text":"설명란에 재사용 금지 문구 없음(2026-12-26 확인)","broadcaster":"지상파 아님(개인 채널)","policy":"AGENTS.md 2026-12-10 원본 선택 정책","independently_verified":False},
    "production":{"speed":1.2,"source_map":{k:{"original_start":s,"joined_at":j} for k,s,j in (("a",14,2),("b",818,10),("c",980,34),("d",1040,40))},"timing_basis":"whisperX 단어 시각 + 음량 측정. 청취하지 않음",**prod}}
