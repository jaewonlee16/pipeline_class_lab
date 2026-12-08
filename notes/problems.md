# 풀 문제 — 올리기를 막는 줄과 지킬 기능을 깨뜨릴 수 있는 줄만

근거: `notes/gap.md`(차이 분석) · `notes/keep.md`(지킬 기능) · `notes/request.md`(요청).
문제마다 넷을 적는다: 문제 · 근거 · 완료 상태(풀렸다고 볼 상태) · 확인 방법(내가 직접 해 볼 것).
아래 「새 환경」은 4부에서 만들 Python 3.12 가상환경이고, 「사본 DB」는 올리기 전에 복사해 둔 `bakerydemodb`다.

## 함께 풀어야 하는 묶음

P1 ~ P6은 서로 얽혀 있다. 판이 묶여 있어 하나만 올릴 수 없고(P1), 목표 판을 깔면 P2 ~ P6 가운데 하나만 남아도 앱이 로딩 단계에서 죽는다. 그래서 「한 번에 올리기」 한 번에 함께 푼다. P7 · P8은 앱이 뜬 뒤에 확인하는 문제다.

## 문제

### P1. 판이 묶여 있어 하나씩 올릴 수 없다 (막는다)
- 문제: wagtail 2.16.3이 `Django<4.1` · `Pillow<10`을 요구하고 Pillow 9.5에는 Linux용 Python 3.12 설치 파일이 없다. 목표 Wagtail 8.1은 `Django>=5.2` · Python `>=3.11`, Django 6은 Python `>=3.12`를 요구한다.
- 근거: `notes/gap.md` 「패키지 — 지금 조합은 Python 3.12에 못 올린다」 · `requirements/base.txt:1,3`
- 완료 상태: 새 환경이 Python 3.12 · Django 6.x · Wagtail 8.1.x이고, 요구 패키지 목록(`requirements/`)이 그 판을 가리킨다.
- 확인 방법: 새 환경에서 `python --version`과 설치된 판 목록(`../setup/kituv.py pip list -p <새 환경>`)을 본다.

### P2. `wagtailfontawesome`을 빼고 아이콘을 대신해야 한다 (막는다 · 메뉴 · 공통을 깬다)
- 문제: 고칠 판이 없는 패키지가 `pkg_resources` · `wagtail.core` · 옛 `format_html`에 기대어 목표 판에서 로딩되지 않는다. 모든 화면의 `<head>`가 이 태그를 부르고, 바닥글 · 빵 부스러기의 `fa fa-*` 아이콘이 이 CSS에 기댄다.
- 근거: `bakerydemo/settings/base.py:65` · `bakerydemo/templates/includes/head.html:30-31` · `templates/includes/footer.html:9-27` · `templates/tags/breadcrumbs.html:11`
- 완료 상태: 패키지가 설치 목록과 INSTALLED_APPS에 없고, 모든 화면이 200이며, 바닥글 · 빵 부스러기 아이콘이 원본처럼 보인다.
- 확인 방법: 홈 · 빵 상세의 바닥글과 빵 부스러기 아이콘을 원본 서버 화면과 나란히 본다.

### P3. 옛 Wagtail 경로(`wagtail.core` · `edit_handlers` · `*ChooserPanel` · `StreamFieldPanel`)를 바꿔야 한다 (막는다)
- 문제: Wagtail 5.0에서 없어진 경로를 앱 코드와 앱 migration 8개가 쓴다. migration도 고치지 않으면 `migrate`가 import에서 죽는다.
- 근거: `notes/gap.md` 「코드」 첫 세 줄 · `grep -rn "wagtail\.core" bakerydemo` 50줄
- 완료 상태: `grep -rn "wagtail\.core\|edit_handlers\|ChooserPanel\|StreamFieldPanel" bakerydemo`가 0줄(`PageChooserPanel`은 8.1에도 있어 남아도 된다), `manage.py check`가 통과한다. migration은 import 경로만 바뀌고 내용은 그대로다.
- 확인 방법: 위 `grep`과 새 환경의 `manage.py check`.

### P4. `wagtail.contrib.modeladmin`을 옮겨야 한다 (막는다)
- 문제: Wagtail 6.0에서 core에서 빠져, 남아 있으면 앱 로딩에서 죽는다. 관리 화면 메뉴만 쓰는 코드라 유저 화면과는 상관없지만 서버가 뜨려면 풀어야 한다.
- 근거: `bakerydemo/settings/base.py:57` · `bakerydemo/base/wagtail_hooks.py:1-2,71-72`
- 완료 상태: `wagtail-modeladmin`(2.5, Wagtail>=7.0) 또는 snippet `ViewSet`으로 옮겨 서버가 뜬다. 어느 쪽인지는 내가 4부 계획에서 고른다.
- 확인 방법: 새 환경에서 서버가 뜨고 `/admin/`에 로그인 화면이 열린다(관리 화면 기능 자체는 범위 밖).

### P5. 검색 — `Query` 이동과 검색 백엔드 교체 (막는다 · 검색을 깰 수 있다)
- 문제: `from wagtail.search.models import Query`가 6.0에서 없어졌다(`wagtail.contrib.search_promotions`로). 8.1의 검색은 `modelsearch` 패키지가 맡아, 맞는 글이나 순서가 달라질 수 있다(추측).
- 근거: `bakerydemo/search/views.py:6,38,41` · `bakerydemo/settings/base.py:44,179-184`
- 완료 상태: `/search/?q=bread`의 결과 목록(종류 머리말 · 순서)과 `?q=zzzz`의 「No results found」가 원본과 같다.
- 확인 방법: 원본 서버와 새 서버에서 같은 검색어로 결과를 나란히 본다. 4부의 검색 테스트.

### P6. django-debug-toolbar를 목표 Django에 맞는 판으로 (막는다)
- 문제: 설치된 3.8.1은 Django 4.1까지다. base 설정에 늘 들어 있어 Django 6에서 로딩이 막힌다.
- 근거: `requirements/base.txt:5` · `bakerydemo/urls.py:5,24` · `bakerydemo/settings/base.py:66,78`
- 완료 상태: Django 6을 지원하는 판(9.x)이 깔리고 서버가 뜬다. dev 화면 아래 디버그 도구가 지금처럼 동작한다.
- 확인 방법: 새 환경의 설치 목록과 서버 기동.

### P7. 데이터 — migration이 페이지 관련 표를 다시 쓴다 (기능을 깰 수 있다)
- 문제: wagtailcore migration 0067 → 0098(Revision · 권한 구조 · 참조 색인)과 StreamField 본문의 JSON 처리가 작업본 DB를 다시 쓴다. 검색어 기록 표(`wagtailsearch_query` · `querydailyhits`)는 8.1 migration이 지운다.
- 근거: `notes/gap.md` 「데이터」 줄들
- 완료 상태: 사본 DB에서 migrate가 끝나고, 페이지 31개 · 이미지 37개, 빵 · 블로그 · 매장 본문, `/api/v2/pages/`(30) · `/api/v2/images/`(37) 응답이 원본과 같다. 검색어 기록이 지워지는 것은 내가 받아들일지 정한다(요청의 「페이지와 이미지」에는 들지 않는다).
- 확인 방법: 사본 DB에서 `manage.py migrate` 뒤 페이지 · 이미지 수, API 두 응답, 본문 화면을 원본과 견준다. 원본 DB는 건드리지 않는다.

### P8. 블로그 태그 정렬 (기능을 깰 수 있다 · 추측)
- 문제: 태그 단추를 `sorted(set(tags))`로 정렬하는데, django-taggit 2 → 6에서 Tag 객체의 비교 방식이 바뀌면 순서가 달라지거나 오류가 날 수 있다.
- 근거: `bakerydemo/blog/models.py:213-219`(정렬은 218줄)
- 완료 상태: `/blog/`의 태그 단추가 baking · dessert · fermentation · fire · grain · sandwich · soda · yeast 순서 그대로이고, 태그를 누르면 그 태그의 글만 남는다.
- 확인 방법: 원본과 새 서버의 `/blog/` 태그 단추와 `/blog/tags/yeast/`를 견준다.

## 올리지 않은 줄 (`notes/gap.md`에는 있지만 이번에 풀 문제가 아니다)

| 줄 | 이유 |
|---|---|
| production 스택(elasticsearch 5 · whitenoise · django-storages · boto3 · django-redis · uwsgi) | 이 실습은 `settings.dev`로 돌리고, 유저 기능 확인에 쓰지 않는다 |
| django-dotenv | 표준 라이브러리만 써서 막지 않을 것(추측) — 막히면 그때 문제로 올린다 |
| `StreamField`의 `use_json_field` 없음 | 8.1에서는 효과가 없어 막지도 깨지도 않는다 |
| `BASE_URL` · `USE_L10N` | 관리 알림 메일 링크와 효과 없는 설정 — 유저 기능과 상관없다(정리는 해도 된다) |
| `DEFAULT_AUTO_FIELD` | 이미 명시해 두어 문제없다 |
| API v2 | 8.1에서 기본 필드 · meta 이름이 같다(8.2부터 경고) — P7에서 응답을 견주며 함께 확인한다 |
| 문의 폼 `form_data` JSON 변환 | 기존 1건이 올바른 JSON이라 위험이 낮다 — 4부의 문의 테스트로 확인한다 |
| 템플릿 태그(`wagtailcore_tags` 등) | 8.1에도 같은 이름으로 있다 |
| 프런트 JS(jQuery 1.12 · Bootstrap 3) | 올리기와 이어지지 않는다. 지원이 끝난 것은 별개 과제 |
| 초기 데이터 fixture(`load_initial_data`) | 새 DB를 만들 때만 깨진다 — 이번에는 작업본 DB 사본을 migrate한다 |
| 이미지 rendition 화질 · 형식 기본값 | 새로 만드는 rendition에만 걸리고 원본 이미지는 그대로다 |
