# 차이 분석 — 2022년 판(Wagtail 2.16.3 · Django 4.0.10 · Python 3.10) → 목표(Wagtail 8.1 · Django 6 · Python 3.12)

아무것도 고치거나 설치하지 않고 찾기만 했다. 근거는 저장소 파일:줄, PyPI의 패키지 정보(`requires_dist` · `requires_python`), Wagtail 공식 문서 「Upgrading Wagtail」 지원 표와 3.0~8.1 릴리스 노트, Django 4.1~6.1 릴리스 노트다. 직접 확인하지 못한 줄은 「추측」이라고 적었다.
(조사: 2026-12-08. 파일 경로는 저장소 맨 위 기준이고, 앱 코드는 `bakerydemo/` 안쪽이다.)

## 목표 판이 요구하는 것

| 패키지 | 목표 판 | 요구 |
|---|---|---|
| wagtail | 8.1.1 (2026-12-07) | Python `>=3.11` · `Django>=5.2`(지원 5.2 · 6.0 · 6.1) · `Pillow>=9.1.0` · `djangorestframework>=3.18,<4` · `django-taggit>=5.0,<7` · `django-modelcluster>=6.5,<7` · `modelsearch>=1.3.2,<1.4` 등 — https://pypi.org/pypi/wagtail/8.1.1/json |
| Django | 6.0 / 6.1 (최신 6.1.4) | Python `>=3.12` — Django 6.0 릴리스 노트 |
| 지금 고정값 | `requirements/base.txt:1,3` | `Django>=4.0,<4.1` · `wagtail>=2.16,<2.17` — 목표와 범위가 겹치지 않는다 |

## 표

| 구분 | 항목 | 막나 / 깨질 수 있나 | 내용 | 근거 | 위험이 닿는 내 기능(`notes/keep.md`) |
|---|---|---|---|---|---|
| 패키지 | 지금 조합은 Python 3.12에 못 올린다 | 막는다 | wagtail 2.16.3이 `Pillow<10`과 `Django<4.1`을 요구하고, Pillow 9.5.0에는 Linux용 Python 3.12 설치 파일이 없다(Windows 것만). Django 4.0은 Python 3.10까지 → Python · Django · Wagtail을 따로 올릴 수 없다 | https://pypi.org/pypi/wagtail/2.16.3/json · https://pypi.org/pypi/Pillow/9.5.0/json | 전체 |
| 패키지 | `wagtailfontawesome` 1.1.4 (최신 1.2.1, 2020년 뒤 갱신 없음) | 막는다 | `from pkg_resources import parse_version`(setuptools 82부터 없음, Python 3.12 새 가상환경에는 setuptools 자체가 없음) · `from wagtail.core import hooks`(Wagtail 5.0에서 제거) · 인자 없는 `format_html`(Django 6.0에서 제거). 고칠 판이 없어 빼야 한다 | `.venv/.../wagtailfontawesome/wagtail_hooks.py:2,11` · `bakerydemo/settings/base.py:65` · `setup/lock-2022.txt`의 setuptools==81.0.0 고정 | 메뉴 · 공통 — 모든 화면의 `<head>`가 이 태그를 부른다 |
| 패키지 | `wagtail.contrib.modeladmin` | 막는다 | Wagtail 6.0에서 core에서 빠졌다 → `wagtail-modeladmin` 2.5(Wagtail>=7.0, Django 6 지원) 또는 snippet `ViewSet`으로 옮긴다. 관리 화면만 쓰지만 앱 로딩에서 죽는다 | `bakerydemo/settings/base.py:57` · `bakerydemo/base/wagtail_hooks.py:1-2,71-72` · Wagtail 6.0 노트 「Removal of ModelAdmin app」 | 전체(서버가 안 뜬다) |
| 패키지 | django-debug-toolbar `>=3.2,<4` (설치 3.8.1) | 막는다 | 3.8.1은 Django 4.1까지. 최신 9.0.0은 `django>=5.2`. `debug_toolbar.urls`는 그대로 있어 `urls.py`는 둘 수 있다 | `requirements/base.txt:5` · `bakerydemo/urls.py:5,24` · https://pypi.org/pypi/django-debug-toolbar/9.0.0/json | 전체(base 설정에 늘 들어 있다) |
| 패키지 | 함께 깔리는 의존성(django-filter 21.1 · djangorestframework 3.15.1 · django-taggit 2.1.0 · django-modelcluster 5.3 · django-treebeard 4.7.1 · willow 1.4.1 · beautifulsoup4 4.9.3 등) | 막는다(고정값) | 모두 Wagtail 8.1의 최소 판보다 낮다. 직접 고른 패키지가 아니라 새로 풀면 따라온다 | `setup/lock-2022.txt` · wagtail 8.1.1 `requires_dist` | 블로그(태그 = django-taggit) · API(djangorestframework) |
| 패키지 | django-dotenv 1.4.1 (2017년 뒤 갱신 없음) | 깨질 수 있다(낮음) | 표준 라이브러리만 써서 Python 3.12에서도 돌 것(추측) | `bakerydemo/wsgi.py:12,16` | — |
| 패키지 | production 전용: elasticsearch 5 · whitenoise 5.0 · django-storages 1.8 · boto3 2019년판 · django-redis 5.2 · uwsgi | 깨질 수 있다(이 실습의 dev 서버는 안 씀) | ES5 백엔드는 Wagtail 6.0에서 제거, whitenoise 5 · django-redis 5.2는 Django 6 미지원 표기(추측: 일부는 돌 수 있음) | `requirements/production.txt` · `bakerydemo/settings/production.py:51-62` | — (범위 밖: 실습은 `settings.dev`) |
| 코드 | `wagtail.core` import · INSTALLED_APPS `'wagtail.core'` | 막는다 | Wagtail 3.0에서 `wagtail.*`로 옮겨졌고 5.0에서 옛 경로가 없어졌다. 앱 코드와 앱 migration 8개를 합쳐 50줄 | `bakerydemo/settings/base.py:60` · `bakerydemo/urls.py:9` · `base/models.py:16-17` · `blog/models.py:14-15` · `breads/models.py:10-11` · `locations/models.py:9,11` · `search/views.py:5` · `base/templatetags/navigation_tags.py:3` · `grep -rn "wagtail\.core"` 50줄 | 전체 |
| 코드 | 앱 migration 파일의 `wagtail.core.blocks` · `wagtail.core.fields` | 막는다 | 모듈이 없으면 `migrate`가 import에서 죽는다 → migration 파일의 import 경로도 고쳐야 한다(내용은 그대로) | `base/migrations/0001,0002` · `blog/migrations/0001,0003` · `breads/migrations/0001,0003` · `locations/migrations/0001,0003`(8개, `grep -rl`) | 데이터 |
| 코드 | `wagtail.admin.edit_handlers` · `wagtail.images.edit_handlers` · `wagtail.snippets.edit_handlers` · `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel` | 막는다 | 3.0에서 `wagtail.admin.panels`로 옮겨졌고 5.0에서 제거. 패널은 `FieldPanel`로 바꾼다 | `base/models.py:8,19,60,129-130,253,…` · `blog/models.py:13,16,18,38,82-83` · `breads/models.py:7,14,127-128` · `locations/models.py:10,13,123` | 전체(모델 import에서 죽는다) |
| 코드 | `from wagtail.search.models import Query` · `Query.get(q).add_hit()` | 막는다 | Query가 5.0에서 `wagtail.contrib.search_promotions`로 옮겨졌고 6.0에서 옛 자리가 없어졌다(search_promotions는 이미 INSTALLED_APPS에 있다) | `bakerydemo/search/views.py:6,38,41` · `settings/base.py:44` · Wagtail 6.0 노트 | 검색 |
| 코드 | `WAGTAILSEARCH_BACKENDS` `wagtail.search.backends.database` | 깨질 수 있다 | 8.1에서는 `modelsearch` 패키지로 넘어가는 이름만 남아 있다. 검색 결과의 순서 · 맞는 글이 달라질 수 있다(추측 — 올린 뒤 테스트로 본다) | `bakerydemo/settings/base.py:179-184` · Wagtail 7.2 노트 | 검색 |
| 코드 | `StreamField(...)`에 `use_json_field` 없음(7곳) | 깨질 수 있다 → 8.1에서는 문제없음 | 5.x에서는 필수였고 6.0부터 효과 없음. 8.1은 늘 JSON으로 다룬다 | `base/models.py:124,174,306,350` · `blog/models.py:70` · `breads/models.py:101` · `locations/models.py:142` | 빵 · 블로그 · 매장 본문 |
| 코드 | `BASE_URL` · `USE_L10N` 설정 | 깨질 수 있다(낮음) | `BASE_URL`은 5.0부터 안 읽힌다(`WAGTAILADMIN_BASE_URL`), `USE_L10N`은 Django 5.0에서 제거 — 남아 있어도 효과 없음 | `settings/dev.py:8` · `settings/base.py:152` | 매장(영업시간 「9 a.m.」 형식 — 늘 지역화로 바뀜, 추측: 영어라 같다) |
| 코드 | `DEFAULT_AUTO_FIELD = AutoField` | 문제없음 | Django 6.0의 기본값 변경(BigAutoField)을 이미 막아 두었다 | `settings/base.py:91` | — |
| 코드 | `RoutablePageMixin` 태그 경로 · 태그 정렬 `sorted(set(tags))` | 깨질 수 있다 | 경로 기능은 8.1에도 있다. Tag 객체 정렬은 django-taggit 2 → 6에서 비교 방식이 바뀌면 순서가 달라지거나 오류가 날 수 있다(추측) | `blog/models.py:181-219`(정렬은 218줄) | 블로그(태그 단추 순서 · 거르기) |
| 코드 | API v2 `PagesAPIViewSet` · `ImagesAPIViewSet` | 문제없음(8.1 기준) | 목록 기본 필드(`title, html_url, slug, first_published_at`)와 meta 이름이 2.16.3과 8.1.1에서 같다(조사 에이전트가 두 판의 코드를 견줘 봄). 8.2부터 경고, 9.0에서 제거 예정 | `bakerydemo/api.py:1-15` · Wagtail 8.1 노트 「Upcoming deprecation of the v2 API」 | 외부 연동 API |
| 코드 | 문의 폼 `AbstractEmailForm` | 깨질 가능성 낮음 | `form_data`가 JSONField로 바뀌었지만 코드는 그대로 둬도 된다 | `base/models.py:18,342` · Wagtail 3.0 노트 | 문의 |
| 템플릿 | `{% load wagtailfontawesome %}{% fontawesome_css %}` | 막는다 | 위 `wagtailfontawesome` 줄과 같은 원인. 바닥글 · 빵 부스러기의 `fa fa-*` 아이콘은 이 CSS에 기대므로 빼면 대신할 CSS를 넣어야 화면이 같다 | `templates/includes/head.html:30-31` · `templates/includes/footer.html:9-27` · `templates/tags/breadcrumbs.html:11` | 메뉴 · 공통(바닥글 아이콘) |
| 템플릿 | `wagtailcore_tags` · `pageurl` · `image` · `wagtailuserbar` · `richtext` | 문제없음 | 8.1에도 같은 이름으로 있다 | `templates/base.html:1,8` · `templates/base/home_page.html:2,16` | — |
| 프런트 | jQuery 1.12.4 · bootstrap.js 3.3.7 · html5shiv · respond.js | 올리기 때문에 바꿀 필요는 없다 | 사이트 static 파일이고 Wagtail · Django와 이어지지 않는다. ☰ 메뉴는 Bootstrap 3 JS가 그대로 맡는다. 지원이 끝난 것은 따로 풀 과제다 | `templates/base.html:42-43` · `templates/includes/head.html:27,46-47` · `templates/tags/top_menu.html:7` | 메뉴(☰) — 이번 올리기로는 안 깨진다 |
| 데이터 | wagtailcore migration(지금 0066 → 8.1 0098) | 데이터를 다시 쓴다 | PageRevision → Revision, 그룹 권한 구조 변경, 로그 JSON 변환, 참조 색인 생성. 2.16 → 8.1 사슬이 이어지므로 한 번에 migrate할 수 있다(추측 — 사본 DB에서 확인) | 조사 에이전트가 8.1 migration 목록과 `django_migrations`를 견줌 | 데이터(페이지 수) |
| 데이터 | StreamField 본문(7개 표, 27행) | 깨질 수 있다 | 27행 모두 올바른 JSON이다. 8.1은 JSON으로 읽고, `makemigrations`가 바뀐 필드를 만들면 SQLite가 표를 다시 만든다(추측 — 사본 DB에서 `makemigrations --dry-run`으로 확인) | 조사 에이전트의 SQLite 조회(읽기 전용) | 빵 · 블로그 · 매장 · 홈 본문 |
| 데이터 | 검색어 기록 `wagtailsearch_query` · `querydailyhits` | 데이터가 지워진다 | 8.1의 wagtailsearch 0008이 두 표를 지운다. 2.16 → 8.1로 바로 가면 검색어 기록이 사라진다(지키려면 5.x에서 `copy_daily_hits_from_wagtailsearch`). 페이지 · 이미지와는 상관없다 | Wagtail 5.0 노트 「Migration command」 · 8.1 `wagtailsearch/migrations/0008` | 데이터(검색 기록 — 요청의 「페이지와 이미지」에는 안 든다) |
| 데이터 | 초기 데이터 fixture(`load_initial_data`) | 깨진다(새 DB를 만들 때만) | 옛 모델(`wagtailsearch.query`)과 없어진 필드(`grouppagepermission.permission_type`)를 담고 있어 8.1에서는 `loaddata`가 실패할 것(추측). 작업본 DB를 migrate하는 길은 영향이 없다 | `bakerydemo/base/management/commands/load_initial_data.py:41` · `bakerydemo/base/fixtures/bakerydemo.json` | 데이터(새로 만들 때) |
| 데이터 | 이미지 37장 · rendition | 깨질 가능성 낮음 | 원본 이미지는 그대로. 7.3 · 8.0의 화질 · 형식 기본값 변경은 새로 만드는 rendition에만 걸린다 | Wagtail 7.3 · 8.0 노트 | 데이터 · 갤러리 |

## 내 체크리스트의 기능별 위험

| 기능(`notes/keep.md`) | 위험 | 이유 |
|---|---|---|
| 메뉴 · 공통 | 높음 | 모든 화면의 `<head>`가 `wagtailfontawesome`을 부른다 — 빼면 바닥글 · 빵 부스러기 아이콘 CSS를 대신 넣어야 한다. ☰ 메뉴 JS는 안 깨진다 |
| 블로그 | 중간 | 태그 경로는 그대로지만 django-taggit 2 → 6에서 태그 정렬이 달라질 수 있다(추측) |
| 빵 · 매장 | 낮음~중간 | StreamField 본문을 JSON으로 다시 읽는다. 영업 상태는 서버 시각에 따라 바뀌므로 테스트는 시각을 고정해야 한다 |
| 검색 | 높음 | `Query` import가 막고, 검색 백엔드가 `modelsearch`로 바뀌어 결과가 달라질 수 있다 |
| 문의 | 낮음 | `form_data` JSON 변환만 있다 |
| 외부 연동 API | 낮음 | 기본 필드와 meta 이름이 같다(8.2부터 경고) |
| 데이터(페이지 · 이미지) | 중간 | migration이 페이지 관련 표를 다시 쓴다. 수는 그대로여야 한다 — 사본 DB에서 확인한다. 검색어 기록은 지워진다 |

## 참고

- 작업본 DB `bakerydemodb`는 화면을 열 때마다 바뀐다: 검색하면 검색어 기록이 늘고(`Query.add_hit`), 이미지를 처음 그리면 rendition 행이 생긴다. 페이지 · 이미지 수는 그대로다. 올리기는 DB 사본에서 한다.
- 「한 번에 올리기」(새 Python 3.12 가상환경에 목표 판을 바로 설치)를 기본으로 하고, migrate가 막히면 Wagtail 지원 표의 LTS 순서(4.1 → 5.2 → 6.3 → 7.0 → 7.4 → 8.1)로 나눠 올린다.
