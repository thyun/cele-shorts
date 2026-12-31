import json
U="https://www.youtube.com/watch?v=2mF41cQ1vIA";T="HI CONFUSED | 카리나의 GOOD STUFF"
S=[(324.86,327.66,.62),(320.1,320.73,.5),(320.75,323.92,.745),(330.14,332.12,.745),(332.2,334.2,.65),(336.2,336.8,.5),(337.43,340.25,.65),(342.0,343.2,.5)]
C=[(324.88,326.05,"여러분 근데 꼭 읽으세요",["꼭"],[324.89,325.19,325.39,325.69]),(326.08,327.6,"저만 힘들 수 없으니까",["저만"],[326.09,326.49,326.79,326.89]),
(320.12,320.72,"최근에",[],[320.13]),(320.77,323.85,"이상 작가님 날개를 읽었는데",["날개"],[320.79,321.49,322.39,323.09]),
(330.16,332.1,"지도의 암실이라는 챕터가 있어요",["지도의 암실"],[330.19,330.49,331.29,331.69]),
(332.22,334.15,"그거를 꼭 읽으셨으면 좋겠습니다",[],[332.29,333.09,333.49,333.99]),
(336.22,336.78,"뭔가",[],[336.25]),(337.44,338.85,"누가 미로에 가둬놓고",["미로"],[337.49,337.89,338.29]),(338.88,340.2,"불을 끈 느낌이었거든요",["불을 끈"],[338.89,339.19,339.5]),
(342.2,343.15,"느껴 보세요",[],[342.29,342.59])]
p={"source_url":U,"source_title":T,"references":[{"url":U,"title":T,"channel":"DAZED KOREA","format":"longform source"}],
"permission":{"status":"미확인(정책상 진행)","license":"YouTube 표준 라이선스","reuse_ban_text":"설명란에 재사용·재업로드 금지 문구 없음(2026-12-23 확인)","broadcaster":"지상파 아님(잡지)","policy":"AGENTS.md 2026-12-10 원본 선택 정책","independently_verified":False},
"production":{"speed":1.2,"timing_basis":"자동 자막 단어 시각 + 100ms 음량 + 장면 전환. 실제 청취하지 않음","caption_text_basis":"자동 자막과 원본 구운 자막 대조(구운 자막은 '장'으로 옮겼으나 음성 자동 자막은 '챕터')",
"burned_subtitle_handling":"약 0.80부터의 구운 자막을 크롭 높이 0.77로 제외","products":"이상 단편집(책). 특정 판본 미식별, 링크 없음. 설명란에 @converse_kr 태그가 있어 신발은 다루지 않음","narration_decision":"넣지 않음","layout_reason":"원본에 분할 화면이 섞여 인물만 크게 자름"},
"shorts":[{"id":"s1_book","content_format":"이야기형","title":"카리나가 혼자\n힘들 수 없다며 한 말","title_highlights":["힘들 수 없다"],"title_names":["카리나"],"highlight_color":[1.0,0.85,0.3],
"upload_title":"카리나가 읽다가 미로에 갇힌 느낌이었다는 소설, 꼭 읽으래요","source":"DAZED KOREA",
"segments":[list(s) for s in S],"segment_crops":[{"width":.49,"height":.77,"top":0.0} for _ in S],
"captions":[[a,b,t] for a,b,t,_,_ in C],"caption_styles":[{**({"highlights":h} if h else {}),"word_times":w} for *_,h,w in C],
"caption_animation":"typewriter","layout":"center","boundary_snap":False,"viewer_question":"뭐가 그렇게 힘들었길래 같이 하자고 하나","payoff":"이상의 소설을 읽고 누가 미로에 가둬놓고 불을 끈 느낌이었다며 '느껴 보세요'로 끝남",
"evidence":["5:24.9~5:27.6 훅","5:20~5:24 날개","5:30~5:34 지도의 암실","5:37~5:43 미로 비유·느껴 보세요"],"order_change":"훅(5:24.9)을 맨 앞으로 이동. 나머지는 원본 순서"}]}
json.dump(p,open("work/2026-12-23/karina-book/plan.json","w"),ensure_ascii=False,indent=2)
