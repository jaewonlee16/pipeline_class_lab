# 지킬 기능 체크리스트 — 버전을 올린 뒤에도 그대로여야 하는 것

한 줄 = 「유저가 하는 일 → 보이는 결과」. 4부의 기능 중심 테스트가 이 목록에서 나온다. 기대값은 지금(2022년 판) 사이트가 실제로 내는 결과다.
범위: 유저가 쓰는 화면과 외부 연동 API. 관리 화면(`/admin/`)은 넣지 않는다.
「요청」 열의 번호는 `notes/request.md` 「유지할 기능」의 줄 순서다. 모든 줄은 2026-12-08 원본 서버(예제 데이터)에서 확인했다.

## 메뉴 · 공통 (요청 1)
- 홈 `/`을 열면 → 제목 「Welcome to the Wagtail Bakery!」와 빵 · 매장 · 블로그 소개 묶음(「Our most excellent bread」 등)이 보인다
- 위 메뉴를 누르면 → About `/about/` · Breads `/breads/` · Locations `/locations/` · Blog `/blog/` · Gallery `/gallery/` · Contact Us `/contact-us/` 여섯 화면으로 간다(모두 200)
- 창 폭을 좁히면 → 메뉴가 접히고, ☰ 단추(`navbar-toggle`, `data-toggle="collapse"`)를 누르면 메뉴가 펼쳐진다 — jQuery 1.12.4 + bootstrap.js 3.3.7에 기댄다
- 모든 화면 아래 → 「Copyright The Wagtail Bakery , 2019. All rights reserved.」와 빵 문구가 있는 바닥글이 보인다
- 없는 주소를 열면 → 404 화면이 보인다

## 블로그 (요청 2)
- `/blog/`를 열면 → 글이 게시일 최신순으로 보인다: The Great Icelandic Baking Show · Desserts with Benefits · Bread and Circuses · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread · Tracking Wild Yeast
- 태그 단추(baking · dessert · fermentation · fire · grain · sandwich · soda · yeast)를 누르면 → `/blog/tags/<태그>/`에 그 태그의 글만 남는다 — 예: yeast → Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda
- 없는 태그 주소를 열면 → `/blog/`로 돌아간다(302)

## 빵 (요청 3)
- `/breads/`를 열면 → 빵 목록이 보이고 빵마다 원산지(Origin)와 종류(Type)가 보인다 — 예: 첫 빵 Origin Afghanistan · Type Flatbread. 빵 11개가 한 쪽에 다 보인다(12개씩 나누므로 `?page=2`는 마지막 쪽인 1쪽을 다시 보인다)
- 빵 상세를 열면 → 원산지와 종류가 보인다 — 예: `/breads/anadama-bread/` Origin United States (New England) · Type Yeast bread

## 매장 (요청 4)
- `/locations/`를 열면 → 매장 목록(Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik)이 보인다
- 매장 상세를 열면 → 요일별 영업시간이 보인다 — 예: `/locations/reykjavik/` MON : 9 a.m. - 6 p.m. · TUES : 9 a.m. - 8 p.m.
- 매장 상세를 열면 → 지금 시각에 따라 「This location is currently open」 또는 「Sorry, this location is currently closed」가 보인다 — 서버 시각에 따라 바뀌므로 테스트는 시각을 고정해 영업 중 · 영업 끝 둘 다 본다

## 검색 (요청 5)
- `/search/?q=bread`로 검색하면 → 맞는 빵 · 블로그 글이 「Bread Bagel」 · 「Blog post: Bread and Circuses」처럼 종류 머리말과 함께 나온다
- 맞는 것이 없으면(`?q=zzzz`) → 「No results found」가 보인다

## 문의 (요청 6)
- `/contact-us/`에서 subject · your_name · your_email · purpose(Comment / Question / Feedback) · body를 채워 보내면 → 감사 화면(「Thanks! We've received your message and will get back to you shortly.」)이 뜬다
- 문의를 보내면(화면에 안 보이는 결과) → 제출 기록이 하나 저장되고, us@example.com 으로 알림 메일이 한 통 나간다 — 확인은 되돌릴 수 있게(트랜잭션 되돌림 · 메모리 메일) 했다
- 필수 칸을 비우거나 purpose에 없는 값을 보내면 → 저장되지 않고 폼이 다시 보인다

## 소개 · 갤러리
- `/about/`을 열면 → 「About」 화면이 보인다
- `/gallery/`를 열면 → 이미지 11장이 보인다

## 외부 연동 API (요청 7)
- `/api/v2/pages/`를 열면 → JSON에 `meta.total_count` 30과, 항목마다 `id` · `meta`(type · detail_url · html_url · slug · first_published_at · locale) · `title`이 그대로 있다
- `/api/v2/pages/?type=breads.BreadPage`처럼 종류로 거르면 → 그 종류만 나온다(빵 11개). 한 번에 20개까지만 받고, `limit`이 20을 넘으면 400과 `{"message": "limit cannot be higher than 20"}`이 나온다
- `/api/v2/images/`를 열면 → `meta.total_count` 37
- `/sitemap.xml`을 열면 → 사이트맵 XML이 나온다(200)

## 데이터 (요청 8)
- 작업본 DB `bakerydemodb`의 페이지 31개(API에 보이는 30개 + 루트)와 이미지 37개가 올린 뒤에도 그대로다
