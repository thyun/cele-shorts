import json
from pathlib import Path
R=Path(__file__).resolve().parents[3]; O=R/"output/2026-12-28/leejihye-watch-v2"
U="https://www.youtube.com/watch?v=rlbB6hx3Ph8"
T="이지혜가 결혼기념일 선물로 산 515만 원 시계, 남편이 보낸 돈을 확인한 순간"
D=f"""결혼 9주년 선물을 두 달째 못 받은 이지혜가 남편과 함께 국세청 압류품 경매장에 갔어요.

시계는 430만 원에 낙찰됐고, 수수료까지 더하니 515만 1,400원. 이지혜가 먼저 결제하고, 남편한테 얼마를 입금할지 생각해 보라고 했어요. 130만 원을 낸다던 남편, 통장을 확인해 보니 금액이 달랐어요.

금액은 모두 원본 영상 속 내용이고, 대화는 원본의 일부를 짧게 줄였어요.

출처: 밉지않은 관종언니 {U}
#이지혜 #문재완 #결혼기념일"""
G="이지혜 문재완 관종언니 밉지않은관종언니 이지혜남편 결혼기념일 결혼기념일선물 부부 연예인부부 국세청경매 압류품경매 서울옥션 샤넬시계 명품시계 연예인유튜브".split()
tags=" ".join("#"+g for g in G)
j=lambda n,x:(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n")
j("publish.json",{"channel_id":"UCA-pu2gKCfA5551Y7zWk0Kg","file":"output/2026-12-28/leejihye-watch-v2/s1_watch.mp4","format":"celebrity","title":T,"description":D,"tags":tags,"affiliate":False,"ai_disclosure":False,
"ai_disclosure_reason":"실제 원본 장면의 컷 편집·배속·자막뿐. 첫 장면에 약 5초 앞의 본인 음성을 얹었으나 생성·합성한 음성이나 장면은 없음",
"sources":[{"url":U,"rights":"미확인(정책상 진행). 표준 라이선스, 개인 채널, 설명란 재사용 금지 문구 없음(2026-12-26 확인)"}],
"experiment":"크게 웃는 얼굴과 '남편이 얼마를 보냈나'라는 질문 하나로 시작해 끝에서 답을 주면 계속 시청함 55%를 넘는가","publish_at":"2026-12-30T18:00:00+09:00"})
(O/"upload.txt").write_text(f"""[올릴 파일]
s1_watch.upload.mp4

[제목]
{T}

[설명]
{D}

[태그]
{", ".join(G)}

[설정]
- 아동용: 아니요
- 유료 프로모션: 아니요 (협찬·제휴 태그 없음)
- AI 사용(변경된 콘텐츠): 아니요 (실제 장면의 컷 편집·배속·자막뿐)
- 구독 피드에 게시·알림: 해제
- 제품 태그: 태그 없음 (샤넬 시계의 정확한 모델을 확인하지 못함)
- 권장 공개 시각: 2026-12-30 18:00 (한국 시간). 12-29 18:00은 류현진 편 권장 시각
""")
f=lambda a,b:{"fact":a,"source_timecode":b}
t="515만 원짜리 결혼기념일 선물\n이지혜 남편이 실제로 보낸 돈"
j("output.json",{"reference":"docs/playbook.md","recorded_on":"2026-12-28","source_url":U,"shorts":[{"id":"s1_watch",
"source_facts":[f("남편이 결혼기념일 선물을 안 해 줬다고 말함","0:16–0:18"),f("시계 430만 원 낙찰","13:39–13:41"),f("계산기 화면 4,300,000×1.198=5,151,400","13:58"),f("남편에게 얼마 입금할지 알려 달라고 함","16:21–16:23"),f("130만 원 낸다고 했는데 200만 원 입금(화면 자막)","17:56–18:01")],
"thumbnail_candidates":[{"title":t}],"selected_title":t,"selection_reason":"2026-12-28 사용자가 시안을 선택","opening_check":"첫 프레임부터 자막과 타이틀 표시, 프레임 확인","upload_title":{"selected":T},"description":D,"hashtags":tags,
"unmet_conditions":["소리를 귀로 듣지 않음(음성 인식으로 대조)","'200만 원'은 음성 인식이 '500만 원'으로 적어 원본 화면 자막을 따름","CapCut 프로젝트를 앱에서 열어 보지 않음","심사 미실행"]}]})
p=R/"references/references.json"; raw=p.read_text(); d=json.loads(raw)
x=next(s for s in d["sources"] if s["url"]==U); x["status"]="사용"; x["used"]="12-28 시계 편 제작(output/2026-12-28/leejihye-watch-v2). 반지 장면은 미사용"
ind=len(raw.split("\n")[1])-len(raw.split("\n")[1].lstrip())
p.write_text(json.dumps(d,ensure_ascii=False,indent=ind)+("\n" if raw.endswith("\n") else ""))
r=R/"references/reports/2026-12-28.md"
r.write_text(r.read_text().rstrip()+"""

## 추가 기록: 이지혜 시계 편 제작 (사용자 선택)

- 결과: `output/2026-12-28/leejihye-watch-v2/`(23.2초). 올릴 파일은 `s1_watch.upload.mp4`, 입력할 문구는 `upload.txt`. 권장 공개 시각 12-30 18:00.
- 업로드 제목: """+T+"""
- CapCut 프로젝트: `2026-12-28-"""+T+""" (2)`. 앱에서 열어 보지는 않았다. `(2)`가 없는 것은 비교용 v1이다.
- 시안과 달라진 점: 내레이션을 넣지 않았다. '얼마 입금할 건지 잘 생각해 보고 알려 주세요' 장면을 찾아 원본 대사만으로 이었다.
- 첫 화면(17:59)에만 약 5초 앞의 본인 음성을 얹었다. 나머지는 원본 순서다.
- '200만 원'은 음성 인식과 자동 자막이 모두 '500만 원'으로 적었다. 원본 화면 자막의 200만 원을 따랐다. 소리는 귀로 듣지 않았다.
- 제품 태그 없음. 심사 미실행. 업로드 대기 중.
""")
