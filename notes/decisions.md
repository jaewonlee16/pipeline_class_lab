# 판단 기록 — 한 줄에 하나, 까닭과 함께

| 날짜 | 판단 | 까닭 | 정한 사람 |
|---|---|---|---|
| 2026-12-08 | modeladmin은 `wagtail-modeladmin` 2.5 패키지로 옮긴다(snippet ViewSet으로 다시 쓰지 않는다) | import 한 줄과 INSTALLED_APPS 한 줄만 바뀐다. 관리 화면은 유지할 기능 범위 밖이다 | Claude(사람 확인 필요) |
| 2026-12-08 | 아이콘은 Font Awesome 4.7 CSS · 글꼴을 `bakerydemo/static/wagtailfontawesome/`에 그대로 두고 head에서 직접 링크한다 | 패키지에는 목표 판에 맞는 판이 없다. 주소가 원본과 같아 화면이 그대로다 | Claude |
| 2026-12-08 | 예제 데이터 fixture를 새 형식으로 바꾼다: 페이지에 `locale: 1`, 권한 `permission_type` → `permission`, 검색어 기록을 `wagtailsearchpromotions`로 | 8.1은 fixture 적재 때 locale을 채우지 않고, 옛 칸과 옛 모델이 없다. 값은 실제 DB와 같다. 테스트와 기대값은 고치지 않았다 | Claude(사람 확인 필요) |
| (미정) | 검색 「bread」에 Bagel이 나오던 원본 동작 | 원본 버그다. 검색 색인에서 이미지 「Rye Bread」(id 39)와 페이지 Bagel(id 39)이 번호만 같은데, 2.16 DB 검색이 종류를 가리지 않고 번호로 페이지를 찾았다. 8.1은 고쳐 Bagel이 빠진다 → k14 실패 | 사람 |
| (미정) | 검색어 기록 5건(`wagtailsearch_query`)이 DB 사본 migrate 뒤 0건 | 8.1 migration이 옛 표를 지우고 새 표로 옮기지 않았다. 페이지 31 · 이미지 37 · 문의 1건은 그대로다 | 사람 |
