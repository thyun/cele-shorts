import json
P='/Users/thyun/Desktop/workspace/cele-shorts/references/references.json'
d=json.load(open(P))
H='history 조회 결과 사용·생성 이력 없음(2026-12-14)'
STD='표준(yt-dlp license 필드 비어 있음, CC BY 표기 없음)'
B='scout_2026_12_14_gift_talk'
AUTO='자동 자막(ko-orig), 음성 미청취'
new=[
{
 "celebrity":"김나영","title":"요즘 꽂힌 확신의 겨울템! 완벽한 터틀넥, 매일 입는 코듀로이 팬츠, 겨울 간식 등등등",
 "url":"https://www.youtube.com/watch?v=P-Cd8xDvACs","channel":"김나영의 nofilterTV(노필터티비)","channel_type":"개인",
 "upload_date":"2026-12-06","duration":"22:33","views":"31.2만(2026-12-14 확인)","license":STD,
 "reuse_ban_check":"설명란에 재사용·재업로드 금지 문구 없음(2026-12-14 확인). 화면 문구는 미확인",
 "sponsorship":"설명란 협찬·유료광고 표기 없음. 16:50 노스페이스 패딩은 본인이 광고 모델이라고 언급(광고 관계 있음)",
 "history_check":H,"status":"후보","found_on":"2026-12-14","found_by":"shorts-scout",
 "scenes":[
  {"time":"0:28~1:40","item":"전자레인지로 데우는 라벤더 향 애착인형(설명란 '워미스 애착인형')",
   "first_line":"이거 제가 어제 선물 받았어요. 이 언니가 저를 위해서 이걸 사 놨대요 / (남편·아이들이 향을 싫어해서) 남편과 따로 자고 싶으신 분들은 이거 하세요",
   "first_line_elements":["관계","의외의 감정"],"transcript_basis":AUTO,
   "product_identified":"설명란 챕터명 '워미스 애착인형'(Warmies로 추정, 모델 미확인)",
   "affiliate":"웹 검색으로 쿠팡 판매 페이지를 찾지 못함(2026-12-14). 편집자 확인 필요",
   "risks":["숙면 효과로 오해될 수 있는 '잠이 솔솔' 발언","전자레인지 가열 제품 사용 안내"]},
  {"time":"9:18~10:55","item":"발 온열기(설명란 '보이러 발온열기') + 선물받은 룸슈즈",
   "first_line":"발이 따뜻하지 않으면 사람 조급해져. 예민해지고 싸움도 많이 해요 / 두 개가 도착해 가지고… 하나 반품했어요 / 사람한테 기대지 마세요. 사람은 다 변해요",
   "first_line_elements":["의외의 감정","구체적 행동"],"transcript_basis":AUTO,
   "product_identified":"Beurer(보이러) 풋워머로 추정(모델 미확인). 룸슈즈는 설명란 '크라운구스 룸슈즈'",
   "affiliate":"코스트코 코리아 보이러 풋워머 59,900원 확인, 쿠팡 판매는 웹 검색으로 확인 못함(2026-12-14)",
   "risks":["혈액순환·수족냉증 등 건강 효과로 확대 금지('키 큰 사람은 다리까지 피가 가는 게 불리하대요' 발언)","전기 온열기 안전"]},
  {"time":"20:03~21:47","item":"안경 세정제(설명란 '싹싹 안경세정제', 안경점 사장님 선물)",
   "first_line":"그냥 반신반의하면서 받았는데 닦고 진짜 기절했어요 / 이거 제가 파는 거 아니에요",
   "first_line_elements":["관계","시연 결과"],"transcript_basis":AUTO,
   "product_identified":"설명란 '싹싹 안경세정제'. 제조사·정확한 제품 미확인",
   "affiliate":"미확인",
   "risks":["렌즈 코팅 손상 여부 등 효능 단정 금지"]},
  {"time":"13:05~13:45","item":"한살림 카카오파이",
   "first_line":"한 박스에 네 개가 들어 있어요. 근데 다섯 개 정도 넣을 수 있을 거 같지 않아? … 한살림 관계자님, 여섯 개 넣어주세요",
   "first_line_elements":["숫자"],"transcript_basis":AUTO,
   "product_identified":"한살림 카카오파이(설명란 챕터명)",
   "affiliate":"한살림 조합원 판매 상품이라 쿠팡 제휴 어려울 가능성(미확인)","risks":[]}
 ],
 "demand_signal":"원본 8일 만에 31.2만. 같은 원본·제품 쇼츠는 검색에서 찾지 못함(2026-12-14)",
 "competition":"같은 원본으로 만든 쇼츠 검색 결과 없음(2026-12-14, yt-dlp 검색 기준)",
 "note":"PD(지수)와 주고받는 장면이 많음. 겨울 시즌 소재. 한 원본에서 두세 편 가능(인형/발온열기/안경세정제). 크롭은 김나영 단독 위주라 쉬울 것으로 예상(화면 미확인)",
 "batch":B,"history":[B]
},
{
 "celebrity":"최화정, 김호영","title":"5분마다 대박사건 터트리는 국민남매 최화정♡김호영 (+패션대결, 선물대결)",
 "url":"https://www.youtube.com/watch?v=XQDdF7K4ux0","channel":"안녕하세요 최화정이에요","channel_type":"개인",
 "upload_date":"2026-12-03","duration":"24:11","views":"129만(2026-12-14 확인)","license":STD,
 "reuse_ban_check":"설명란에 재사용·재업로드 금지 문구 없음(2026-12-14 확인). 화면 문구는 미확인",
 "sponsorship":"위프(Whiff) 탈취제 유료 광고·제휴 링크·이벤트 표기 있음. 광고 구간은 자막상 15:41~17:04",
 "history_check":H,"status":"후보","found_on":"2026-12-14","found_by":"shorts-scout",
 "scenes":[
  {"time":"17:05~17:46","item":"밀크 향 치약·칫솔 키링(김호영이 선물)",
   "first_line":"이걸 내가 달고 다녔더니 송은이 누나랑 숙이 누나도 막 뭐냐고 … 오늘 남들한테 거의 한 달에 한 5천 쓰나 봐요",
   "first_line_elements":["관계","돈"],"transcript_basis":AUTO,
   "product_identified":"미식별(치약 칫솔 모양 키링, 밀크 향 언급)","affiliate":"미확인",
   "risks":["위프 광고 구간 바로 뒤라 경계 확인 필요","'5천'의 단위(원/만원) 자동 자막만으로 불명확"]},
  {"time":"19:52~20:29","item":"립밤 겸 치크 멀티 스틱(김호영 소지품을 최화정이 탐냄)",
   "first_line":"왠지 내가 이거 갖고 다니니까… 혹시나 말을 하면 주고 안 말하면 안 줘야 돼. 나 딱 말했잖아",
   "first_line_elements":["관계"],"transcript_basis":AUTO,
   "product_identified":"미식별(자동 자막 '미제글루'는 오인식 가능)","affiliate":"미확인","risks":["제품 미식별"]},
  {"time":"21:09~21:34","item":"김호영 가방 속 접이식 안경(4,900원, 쿠팡)",
   "first_line":"4,900원인가? … 쿠팡에서 … 이런 거 내가 해외 갈 때 갖고 가. 잃어버려도 되는 용으로",
   "first_line_elements":["돈","구체적 행동"],"transcript_basis":AUTO,
   "product_identified":"미식별(돋보기·선글라스 여부 미확인)","affiliate":"쿠팡 구매 발언만 있음, 상품 미확인",
   "risks":["제품 미식별","장면 짧음"]}
 ],
 "demand_signal":"원본 11일 만에 129만. 같은 원본 쇼츠는 검색에서 찾지 못함. 김호영 본인 채널 '선물 VVIP' 영상(2025-10-10) 70.9만",
 "competition":"같은 원본으로 만든 쇼츠 검색 결과 없음(2026-12-14)",
 "note":"두 사람 투샷이 많아 크롭 판단 필요. 맛집·토크 비중이 크고 제품 장면은 후반(17~22분)에 몰려 있음",
 "batch":B,"history":[B]
},
{
 "celebrity":"최화정","title":"최화정 돈 값 제대로 하는 2026년 잘산템 대공개(+한우 수육 비법)",
 "url":"https://www.youtube.com/watch?v=kJoyULMviXc","channel":"안녕하세요 최화정이에요","channel_type":"개인",
 "upload_date":"2026-11-12","duration":"20:50","views":"86.4만(2026-12-14 확인)","license":STD,
 "reuse_ban_check":"설명란에 재사용·재업로드 금지 문구 없음(2026-12-14 확인). 화면 문구는 미확인",
 "sponsorship":"라비킷 세제 유료 광고 표기·링크 있음(자막상 15:25~16:50). 쿠팡 벨트 50개 내돈내산 경품 이벤트",
 "history_check":H,"status":"후보","found_on":"2026-12-14","found_by":"shorts-scout",
 "scenes":[
  {"time":"2:49~3:38","item":"빨간 벨트(설명란: 쿠팡에서 산 벨트)",
   "first_line":"내일 우리가 1시에 모여서 촬영하니까 새벽 2시뿐이 없잖아 … 세일해서 18,000원 샀나? 아주 훌륭해요",
   "first_line_elements":["돈","구체적 행동"],"transcript_basis":AUTO+", 쿠팡 구매는 설명란",
   "product_identified":"미식별(쿠팡 벨트, 브랜드 미확인)","affiliate":"쿠팡 구매 확인(설명란), 상품 페이지 미확인",
   "risks":[]},
  {"time":"6:23~7:19","item":"자라×존 갈리아노 캐시미어 스웨터",
   "first_line":"자라에서 40만 원, 50만 원. 아니면 다른 매장에서는 300, 500이야",
   "first_line_elements":["돈"],"transcript_basis":AUTO,
   "product_identified":"자라 존 갈리아노 협업 캐시미어 스웨터(모델 미확인, 본인 발언상 품절)",
   "affiliate":"쿠팡 판매 가능성 낮음","risks":["품절 상품"]},
  {"time":"13:46~14:00","item":"자라 가방 + 초록색 끈",
   "first_line":"자라에서 한 5, 6만 원일 거야. 완전히 뭐 딱 미우미우지",
   "first_line_elements":["돈"],"transcript_basis":AUTO,
   "product_identified":"미식별","affiliate":"쿠팡 판매 가능성 낮음",
   "risks":["타 브랜드(미우미우) 비교 표현"]}
 ],
 "demand_signal":"셀럽언니 '최화정 원피스 촬영 직전 쿠팡으로 살려낸 로켓배송 벨트'(https://www.youtube.com/shorts/kX3ahUL-2Mg) 6,186회(2026-12-14 확인)",
 "competition":"같은 원본의 벨트 장면 쇼츠 1편 확인(셀럽언니, 약 6천 회)",
 "note":"패션 소품 위주라 제품 특정이 어려움. 0:11 오프닝 예고 '쿠팡에서 샀는데 완전히 뭐 딱 미우미우지'는 본문 13:55 장면(자라)과 섞인 편집으로 보여 1단계에서 확인 필요",
 "batch":B,"history":[B]
},
{
 "celebrity":"이민정","title":"이민정이 쓰는 룸 향기템 6종 공개 *집에 놀러온 사람들이 무조건 물어봄",
 "url":"https://www.youtube.com/watch?v=f9EtCd1vmk8","channel":"이민정 MJ","channel_type":"개인",
 "upload_date":"2026-08-18","duration":"19:16","views":"9.9만(2026-12-14 확인)","license":STD,
 "reuse_ban_check":"설명란에 'Copyright ⓒ 2025 Studio Episode - All Rights Reserved' 저작권 표기만 있고 재사용·재업로드 금지 문구는 없음(2026-12-14 확인)",
 "sponsorship":"설명란 협찬 표기 없음",
 "history_check":H,"status":"후보","found_on":"2026-12-14","found_by":"shorts-scout",
 "scenes":[
  {"time":"9:26~9:43","item":"시트러스 향 고체 방향제(자동 자막 '플로우캄의 시트러스')",
   "first_line":"제가 최근에 선물 받았거든요. 2만 원대입니다. 쿠팡에. 너무 좋아서 여기 거를 다 샀어요",
   "first_line_elements":["관계","돈","구체적 행동"],"transcript_basis":AUTO,
   "product_identified":"미확정(브랜드명 자동 자막 오인식 가능)","affiliate":"쿠팡 판매 발언 있음, 상품 페이지 미확인",
   "risks":["피톤치드 등 효능 발언 주의"]},
  {"time":"11:29~12:35","item":"이솝 올루스 아로마틱 룸 스프레이로 추정",
   "first_line":"사람들이 자꾸 물어보시더라고요 … 이거는 한 세 병째 된 거 같아요",
   "first_line_elements":["관계","숫자"],"transcript_basis":AUTO,
   "product_identified":"자동 자막 '올루스 아로마틱 룸 스프레이'. Aesop Olous로 추정, 화면 미확인",
   "affiliate":"미확인","risks":[]}
 ],
 "demand_signal":"같은 원본·제품 쇼츠는 검색에서 찾지 못함(2026-12-14)",
 "competition":"없음(검색 기준)",
 "note":"게스트(향수 틱톡커 '리사')와 함께 시향하는 2인 구성. 게시 약 4개월 전이라 최근성 기준(3개월)을 약간 넘음. 겨울 집들이 선물 맥락(12:29 '40대 남자분 집들이')으로 시즌 연결 가능",
 "batch":B,"history":[B]
},
{
 "celebrity":"서은광(BTOB)","title":"인스타 광고만 보면 지갑 여는 서은광의 내돈내산 추천템",
 "url":"https://www.youtube.com/watch?v=yrDZGbzM1UU","channel":"서은광","channel_type":"개인",
 "upload_date":"2026-11-04","duration":"20:00","views":"4.8만(2026-12-14 확인)","license":STD,
 "reuse_ban_check":"설명란에 재사용·재업로드 금지 문구 없음(2026-12-14 확인)",
 "sponsorship":"설명란 'NO 광고, NO 협찬' 명시",
 "history_check":H,"status":"후보","found_on":"2026-12-14","found_by":"shorts-scout",
 "scenes":[
  {"time":"1:02~4:40","item":"신발 냉각·탈취 스프레이(자동 자막 '리디킬')",
   "first_line":"일단 하나만 사봤거든요 … 너무 쏙 들어 가지고 여섯 개입인가 그걸 이제 추가로 바로 주문을 했 / 인스타 광고 보고 속는 셈 치고 샀어요",
   "first_line_elements":["숫자","구체적 행동","의외의 감정"],"transcript_basis":AUTO,
   "product_identified":"리디킬 신발 스프레이로 추정(같은 이름의 '풋 미스트' 리뷰 영상 존재, 화면 미확인)",
   "affiliate":"미확인",
   "risks":["판매처 광고에 무좀·살균 효능 주장 있음, 효능 발언 금지","스태프와 신발 냄새 맡는 개그 장면(인물 비하로 보이지 않게)"]},
  {"time":"10:06~11:03","item":"우유 베개(수면공감)",
   "first_line":"30만 원짜리 … 처음에는 너무 편하거든요. 근데 자다 보면 좀 꺼져서",
   "first_line_elements":["돈","의외의 감정"],"transcript_basis":AUTO,
   "product_identified":"자동 자막 '수면공감 우유베개'(모델 미확인)","affiliate":"미확인",
   "risks":["부정적 평가 포함, 맥락 보존 필요"]}
 ],
 "demand_signal":"원본 조회수 4.8만으로 낮음. 같은 원본 쇼츠 검색 결과 없음(2026-12-14)",
 "competition":"없음(검색 기준)",
 "note":"인지도·수요 신호가 다른 후보보다 약해 예비 순위. 스태프와 대화하는 장면이라 반응은 살아 있음",
 "batch":B,"history":[B]
},
{
 "celebrity":"박명수","title":"(ENG) 기다려! 나 지금 과소비하러 가고 있어! 코스트코 장보기, 찐구매템 추천🛒 | 할명수 ep.303",
 "url":"https://www.youtube.com/watch?v=3jkk1eQY1WE","channel":"할명수","channel_type":"비지상파 방송(JTBC)",
 "upload_date":"2026-10-23","views":"282만(2026-12-14 확인)","status":"제외",
 "reason":"설명란에 '상업적 목적으로 영상 및 스틸을 무단 사용할 경우, 법적 조치' 문구(재사용 금지 명시, AGENTS.md 원본 선택 정책)",
 "history_check":H,"found_on":"2026-12-14","found_by":"shorts-scout","batch":B,"history":[B]
},
{
 "celebrity":"박명수, 미미","title":"(ENG) 지금 일본을 왜 가? 한국의 돈키호테가 있는 동네 소개해 드립니다 | 미미와 남대문 반 바퀴 | 할명수 ep.301",
 "url":"https://www.youtube.com/watch?v=blaOigAWkAc","channel":"할명수","channel_type":"비지상파 방송(JTBC)",
 "upload_date":"2026-10-09","views":"229만(2026-12-14 확인)","status":"제외",
 "reason":"할명수(JTBC) 채널 공통 무단 사용 법적 조치 문구로 재사용 금지 원본으로 판단. 국가기후위기대응위원회 제작 지원 표기도 있음",
 "history_check":H,"found_on":"2026-12-14","found_by":"shorts-scout","batch":B,"history":[B]
},
{
 "celebrity":"한혜진","title":"패션모델의 시골 별장 겨울 준비",
 "url":"https://www.youtube.com/watch?v=8EPNIvUO4gs","channel":"한혜진 Han Hye Jin","channel_type":"개인",
 "upload_date":"2026-11-26","views":"159만(2026-12-14 확인)","status":"제외",
 "reason":"엄마와 동치미·곶감·장작 준비로 구매 제품 장면 없음. 제품 언급은 유료 광고 기미 크림(효능 발언)뿐",
 "history_check":H,"found_on":"2026-12-14","found_by":"shorts-scout","batch":B,"history":[B]
},
{
 "celebrity":"강민경, 이해리(다비치)","title":"돼지력과 쇼핑으로 얼룩진 다비치의 가을방학",
 "url":"https://www.youtube.com/watch?v=ZLXiOtvyxdI","channel":"걍밍경","channel_type":"개인",
 "upload_date":"2026-11-22","views":"176만(2026-12-14 확인)","status":"제외",
 "reason":"유료 광고(치약)와 본인 브랜드(아비에무아) 홍보 비중이 크고, 자동 자막 검색으로 첫 대사 테스트를 통과하는 구매 장면을 찾지 못함(58분 전체 청취는 안 함)",
 "history_check":H,"found_on":"2026-12-14","found_by":"shorts-scout","batch":B,"history":[B]
},
{
 "celebrity":"도경완","title":"시계 3개 미만은 구매 금지",
 "url":"https://www.youtube.com/watch?v=e-pjHKuHYdY","channel":"도장TV","channel_type":"개인",
 "upload_date":"2026-12-05","views":"6만(2026-12-14 확인)","status":"제외",
 "reason":"문스와치 리셀가(정가 55만→100만) 이야기는 돈 요소가 있으나 하루 한정 판매 시계라 구매 안내가 어렵고, 본인도 가성비 최하점이라고 평가",
 "history_check":"history 조회 안 함(제외 판단)","found_on":"2026-12-14","found_by":"shorts-scout","batch":B,"history":[B]
}
]
urls={x['url'] for x in d['sources']}
for n in new:
    assert n['url'] not in urls, n['url']
    d['sources'].append(n)
d['updated_on']='2026-12-14'
open(P,'w').write(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
print(len(d['sources']))
