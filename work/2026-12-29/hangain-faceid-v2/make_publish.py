import json
from pathlib import Path
R=Path(__file__).resolve().parents[3]; J="output/2026-12-29/hangain-faceid-v2"; O=R/J
U="https://www.youtube.com/watch?v=IHAi_h1OxYo"; T="김동준 얼굴로 잠근 휴대폰, 똑같이 분장한 한가인이 열어 봤다"
D=f"""닮은꼴로 유명한 한가인과 김동준. 지난번 만났을 때 한가인 얼굴로는 페이스 아이디가 열리지 않았어요.

왜 안 됐냐는 말이 많아서 이번엔 머리도 옷도 똑같이 맞추고 다시 해 봤어요. 휴대폰에 김동준 얼굴을 등록하고, 남장한 한가인이 들여다본 결과예요.

대화는 원본의 일부를 짧게 줄였어요.

출처: 자유부인 한가인 {U}
#한가인 #김동준 #닮은꼴"""
G="한가인 김동준 자유부인한가인 한가인김동준 닮은꼴 도플갱어 한가인남장 남장메이크업 페이스아이디 FaceID 제국의아이들 연예인닮은꼴 연예인유튜브".split()
tags=" ".join("#"+g for g in G); j=lambda n,x:(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n")
j("publish.json",{"channel_id":"UCA-pu2gKCfA5551Y7zWk0Kg","file":f"{J}/{T}.mp4","format":"celebrity","title":T,"description":D,"tags":tags,"affiliate":False,"ai_disclosure":False,
"ai_disclosure_reason":"실제 원본 장면의 컷 편집·배속·자막뿐. 첫 장면에 약 49초 앞의 김동준 본인 음성을 얹었으나 생성·합성한 음성이나 장면은 없음",
"sources":[{"url":U,"rights":"미확인(정책상 진행). 표준 라이선스, 개인 채널, 설명란 재사용 금지 문구 없음(2026-12-29 확인)"}],
"experiment":"똑같이 꾸민 두 얼굴과 '열릴까'라는 예·아니요 질문으로 시작하면 계속 시청함 55%를 넘는가","publish_at":"2026-12-31T18:00:00+09:00"})
(O/"upload.txt").write_text(f"""[올릴 파일]
upload/{T}.mp4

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
- 제품 태그: 태그 없음 (휴대폰의 정확한 기종을 확인하지 못함)
- 권장 공개 시각: 2026-12-31 18:00 (한국 시간). 12-30 18:00은 이지혜 편 권장 시각
""")
f=lambda a,b:{"fact":a,"source_timecode":b}; t="김동준 얼굴로 잠근 휴대폰\n남장한 한가인이 보면 열릴까"
j("output.json",{"reference":"docs/playbook.md","recorded_on":"2026-12-29","source_url":U,"shorts":[{"id":"s1_faceid","source_facts":[f("지난번에 왜 페이스 아이디가 안 됐냐는 불만이 많았다고 함(김동준)","19:26–19:29"),f("지난번 시도 화면, 안 열림","19:33–19:34"),f("김동준 얼굴 등록 후 열림(화면 자막 '김동준 얼굴 등록 완료')","20:01–20:03"),f("한가인 1차 시도, 안 열림","20:08–20:14"),f("한가인 2차 시도, 확실하게 안 됨","20:22–20:37")],
"thumbnail_candidates":[{"title":t}],"selected_title":t,"selection_reason":"2026-12-29 사용자가 시안을 선택","opening_check":"첫 프레임부터 자막과 타이틀 표시, 프레임 확인","upload_title":{"selected":T},"description":D,"hashtags":tags,
"unmet_conditions":["소리를 귀로 듣지 않음(음성 인식으로 대조)","'열어줄래?'와 '사람들이 다들 불만이'는 음성 인식이 다르게 적어 원본 화면 자막을 따름","CapCut 프로젝트를 앱에서 열어 보지 않음","심사 미실행"]}]})
p=R/"references/references.json"; d=json.loads(p.read_text())
x=next(s for s in d["sources"] if s["url"]==U); x["status"]="사용"; x["used"]="2026-12-29 hangain-faceid-v2 렌더, 업로드 대기"
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n")
r=R/"references/reports/2026-12-29.md"; s=r.read_text()
if "## 추가 기록: 한가인" not in s: r.write_text(s.rstrip()+f"""

## 추가 기록: 한가인 Face ID 편 제작 (사용자 선택)

- 결과: `{J}/`(19.3초). 올릴 파일은 `upload/{T}.mp4`, 입력할 문구는 `upload.txt`. 권장 공개 시각 12-31 18:00(12-30은 이지혜 편).
- 업로드 제목: {T}
- CapCut 프로젝트: `2026-12-29-{T} (2)`. 앱에서 열어 보지는 않았다. `(2)`가 없는 것은 비교용 v1이다.
- 첫 화면(20:16)에만 약 49초 앞의 김동준 음성을 얹었다. 나머지는 원본 순서다. 같은 화면의 '어 됐다'는 한가인이 연 것처럼 보일 수 있어 쓰지 않았다.
- 지난번 시도 장면 약 1초를 넣어 왜 다시 하는지 보이게 했다.
- v2에서 고친 점: 소리와 맞지 않을 수 있는 '안 열려요 지금 안 열려요'를 빼고 '안 열려' 장면으로 바꿨다. 첫 화면을 시안과 같은 순간으로 옮겼다.
- '열어줄래?'와 '사람들이 다들 불만이'는 음성 인식이 다르게 적어 원본 화면 자막을 따랐다. 소리는 귀로 듣지 않았다.
- 제품 태그 없음. 심사 미실행. 업로드 대기 중(대기작 4편: 이지혜, 한가인, 강주은, 최은경).
""")
