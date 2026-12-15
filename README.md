# 혜마켓 라이브 (미니몰)

손님 주문 페이지 = https://hye-market.github.io/live/ · 셀러 관리 = 같은 주소 `#/studio` (혜마켓 오더 🛍 쇼핑몰 → ⚙ 미니몰 관리).
`index.html` 은 빌드된 한 파일이라, 고칠 것은 `scripts/` 스크립트로 덧씌워요 (여러 번 돌려도 같은 결과).

```
python3 scripts/oh_clean.py index.html        # 밝은 화면·틱톡 링크
python3 scripts/oh_home_order.py index.html   # 홈 「① 주문하기」 + 끝난 라이브 지우기 + 입금 캡처 보기
python3 scripts/oh_pro.py index.html          # 전체 디자인(맨 마지막): 흰 바탕·검정 버튼·Pretendard·선 아이콘
```

## 홈 「① 주문하기」 (2026-12-15)
라이브 화면(맨 위 슬라이드) 아래: 닉네임 → 지금 방송 상품 담기 → 정산 대기 상품 → ② 배송지(이 기기에 저장) → ③ 계좌 복사·입금 캡처 첨부 → 제출.
- 받는 방송: 방송 중인 방송, 없으면 「다시보기 주문」을 켠 끝난 방송(24시간 안).
- 주문 이름 = 닉네임(오더혜로 가져오면 고객 이름), 받는 분 성함은 입금자명·요청사항(「받는 분 ○○」).
- 캡처는 비공개 저장소 `live-proof/<가게>/proof/…` (손님은 올리기만, 셀러만 보기). 주문서에는 `live_attach_proof` 로 경로를 붙여요(같은 기기 주문만).
- 장바구니는 방송 화면 장바구니와 같아요(`hye-live-cart-<방송>`).

## 끝난 라이브 지우기
스튜디오 「내 라이브」 끝난 방송의 「🗑 삭제」, 방송 화면 「이 방송 삭제」. 주문이 없으면 완전히 지우고, 주문이 있으면 `live_rooms.hidden_at` 만 채워 목록·홈에서 숨겨요(주문·오더혜 가져오기는 그대로).

## 서버 (live-order, 추가만)
`live_rooms.hidden_at`, `live_orders.proof_path · proof_at`, 저장소 `live-proof` + 정책 3개, 함수 `live_attach_proof(p_order, p_device, p_path)`.

## 전체 디자인 (2026-12-15, 혜: 「전문가적으로」)
`oh_pro.py` — 분홍·민트·그라데이션·그림자·이모지 메뉴를 걷어내고 흰 바탕·검정 버튼·옅은 회색 선·모서리 12px로 통일. 글꼴 Pretendard(jsdelivr, 화면을 막지 않게 늦게 불러옴). 새 화면은 이 규칙(색 `rgb(var(--c-fg/muted/line/bg))`, 버튼 `btn-brand`/`btn-ghost`)을 따라요.

## 무료배송 미션 · 입금 캡처 크게 보기 (2026-12-15)
- 설정 → 입금·배송 「무료배송 미션 안내」(`live_settings.ship_mission`, 추가만) 에 글을 쓰면 「③ 입금 안내」 위에 미션 칸이 보여요. 비우면 안 보임. 유튜브·인스타·틱톡·문의 주소가 버튼으로 붙고, 「미진행 시 배송비」는 `shipping_fee`.
- 첨부한 입금 캡처는 「크게 보기」(또는 사진 누르기)로 전체 화면 확대, 아무 곳이나 누르면 닫혀요.
