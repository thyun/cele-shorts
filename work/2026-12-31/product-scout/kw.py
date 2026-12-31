import json,glob,re,collections
T={}
for f in glob.glob('*.info.json'):
    v=f[:-10]; i=json.load(open(f)); g=sorted(glob.glob(v+'*.json3'))
    if not g: print('nosub',v,i['title']); continue
    ev=[(e['tStartMs']/1000,''.join(x['utf8'] for x in e['segs']).strip()) for e in json.load(open(g[0]))['events'] if e.get('segs')]
    T[v]=(i,ev); print(v,i['upload_date'],i['view_count'],i['channel'],i['title'][:50])
K="올리브유 땅콩버터 감자칩 트러플 견과 김부각 누룽지 만두 새우 연어 베이글 치아바타 요거트 그릭 치즈 버터 꿀 소금 간장 참치액 액젓 육수 코인육수 사골 미역국 갈비탕 냉면 떡볶이 핫도그 소시지 소세지 존슨빌 베이컨 불고기 닭가슴살 아보카도 블루베리 망고 젤리 초콜릿 쿠키 비스킷 과자 커피 라떼 두유 콤부차 탄산수 레몬즙 식초 키친타올 물티슈 휴지 세제 섬유유연제 수세미 행주 지퍼백 랩 치약 칫솔 치실 핸드크림 바디로션 샴푸 비타민 유산균 오메가 콜라겐 수건 양말 김치 김 명란 어묵 우동 라면 파스타 소스 살사 바질페스토 페스토 후무스 크래커".split()
H=collections.defaultdict(dict)
for v,(i,ev) in T.items():
    for k in K:
        h=[t for t,s in ev if k in s]
        if h: H[k][i['channel'][:8]+'/'+v[:4]]=[f"{int(t//60)}:{int(t%60):02d}" for t in h[:3]]
for k,d in sorted(H.items(),key=lambda x:-len(x[1])):
    if len(d)>1: print(k,len(d),dict(d))
