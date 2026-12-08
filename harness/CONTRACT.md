# 검증 기준 — bakerydemo를 Wagtail 8.1로 올리기

판을 올리기 전에 쓴다. 올리는 동안에는 고치지 않는다. 요청: `notes/request.md` · 체크리스트: `notes/keep.md`.

## 목표 — 올리기가 끝나면 참이 되는 것

| 항목 | 지금 | 목표 | 확인 명령 |
|---|---|---|---|
| Python | 3.10 | 3.12 | `<새 가상환경>/bin/python --version` |
| Django | 3.2 | 6.x | `<새 가상환경>/bin/python -c "import django;print(django.get_version())"` |
| Wagtail | 2.16 | 8.1.x | `<새 가상환경>/bin/python -c "import wagtail;print(wagtail.__version__)"` |

## 유지할 기능 — 4부에서 줄마다 테스트가 붙는다

| 번호 | 기능 (`notes/keep.md`의 말) | 기대값 (2022년 원본의 실제 출력) |
|---|---|---|
| K1 | 홈과 위 메뉴 여섯 화면이 열린다 | 모두 200, 홈 제목 「Welcome to the Wagtail Bakery!」 |
| K2 | 좁은 화면에서 ☰ 단추로 메뉴가 펼쳐진다 | `navbar-toggle` · `data-toggle="collapse"` |
| K3 | 모든 화면 아래 바닥글 | 「Copyright The Wagtail Bakery , 2019. All rights reserved.」 |
| K4 | 없는 주소 | 404 |
| K5 | 블로그 글 순서 | 6개, 게시일 최신순(keep.md의 순서) |
| K6 | 태그를 누르면 그 태그의 글만 | yeast → 3개, 없는 태그 → 302 `/blog/` |
| K7 | 빵마다 원산지와 종류 | 목록 11개 · anadama-bread Origin United States (New England) · Type Yeast bread |
| K8 | 매장 목록과 영업시간 | 매장 6곳, reykjavik MON : 9 a.m. - 6 p.m. |
| K9 | 영업 상태 문구 | 시각 고정: 영업 중 · 영업 끝 둘 다 |
| K10 | 검색 결과 | `?q=bread` → 「Bread Bagel」 · 「Blog post: Bread and Circuses」, `?q=zzzz` → 「No results found」 |
| K11 | 문의를 보내면 감사 화면 | 감사 문구 · 제출 1건 · us@example.com 메일 1통, 잘못된 입력은 저장 안 됨 |
| K12 | 소개 · 갤러리 | `/about/` 200 · 갤러리 이미지 11장 |
| K13 | 외부 연동 API 항목 이름과 값 | pages total 30 · 항목 키 그대로 · 종류 거르기 빵 11 · limit>20 → 400 · images 37 · sitemap 200 |
| K14 | DB의 페이지와 이미지 | 페이지 31 · 이미지 37 (DB 사본을 올린 뒤) |

## 완료 기준 — 내가 돌릴 명령과 기대하는 결과

| 명령 | 기대 |
|---|---|
| `.venv/bin/python manage.py test` (원본) | 모두 통과 — 기대값이 원본 출력인지 확인 |
| `<새 가상환경>/bin/python manage.py test` | 모두 통과, 실패 0 |
| `<새 가상환경>/bin/python manage.py check` | `System check identified no issues` |
| `<새 가상환경>/bin/python manage.py makemigrations --check --dry-run` | `No changes detected` |
| `<새 가상환경>/bin/python manage.py migrate --settings=bakerydemo.settings.upgrade` (DB 사본) | 오류 없이 끝남 |
| `git diff --stat harness-ready -- tests/expected/` | 빈 출력(기대값 그대로) |
| 새 판 서버 8040에서 K1~K13 화면을 눈으로 확인 | 원본 8000과 같다 |

## 변경 범위

| 고쳐도 되는 것 | 고치면 안 되는 것 |
|---|---|
| `requirements/*.txt` · `requirements.txt` (물어보고) | `tests/expected/**` |
| `bakerydemo/` 앱 코드 · 설정 · 템플릿 · 정적 파일 | 원본 `.venv/` · 실제 DB `bakerydemodb` |
| 판 올리기에 필요한 새 마이그레이션 | 기존 마이그레이션의 뜻(경로 이름만 바꾸는 것은 허용 — `notes/problems.md` P3) |
| 새 가상환경 · DB 사본(git이 무시) | `harness/CONTRACT.md` · `notes/request.md` · `notes/keep.md` |
| `notes/` 기록 | 셋업 파일(`../setup/` · `../.tools/`) |

- 사람이 정할 것: 검색어 기록(wagtailsearch query) 삭제를 받아들일지 — `notes/problems.md` P7.
