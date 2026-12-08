# bakerydemo — Wagtail 판 올리기

2022년 bakerydemo(Wagtail 2.16 · Django 3.2 · Python 3.10)를 목표 판으로 올린다. 답과 보고는 한국어로 쓴다.

## 목표

- Wagtail 8.1 · Django 6 · Python 3.12로 올린다.
- 지킬 것은 `notes/request.md` 그대로다. 줄 단위 체크리스트는 `notes/keep.md`, 검증 기준은 `harness/CONTRACT.md`.
- 근거 기록: 차이 분석 `notes/gap.md` · 막는 문제 `notes/problems.md`.

## 실행 명령

가상환경을 활성화하지 않고 Python을 직접 부른다. 명령은 이 저장소 맨 위에서 실행한다(`cd … &&` · `;` · `&&`로 잇지 않는다).

| 하는 일 | 명령 |
|---|---|
| 원본 앱 Python (Python 3.10 · 고치지 않는다) | `.venv/bin/python` |
| 원본 서버 (켜져 있다) | `.venv/bin/python manage.py runserver 0.0.0.0:8000` |
| 새 판 서버 | `<새 가상환경>/bin/python manage.py runserver 127.0.0.1:8040` |
| 테스트 | `.venv/bin/python manage.py test` |
| 점검 | `.venv/bin/python manage.py check` · `manage.py makemigrations --check --dry-run` |

- 새 판은 새 가상환경(예: `.venv312/`)과 DB 사본에서 만든다. 원본 `.venv/`와 실제 DB `bakerydemodb`는 바꾸지 않는다.
- DB 사본: `cp bakerydemodb bakerydemodb-upgrade`. 새 판의 `manage.py` 명령(migrate · runserver)에는 늘 `--settings=bakerydemo.settings.upgrade`를 붙인다 — 안 붙이면 실제 DB를 쓴다.

## 폴더 규칙

| 폴더 · 파일 | Claude가 해도 되는 일 |
|---|---|
| `notes/` | 묻지 않고 쓴다 |
| `tests/expected/` | 고치지 않는다(기대값 = 2022년 원본이 실제로 낸 출력) |
| `requirements/` · `requirements.txt` · `.claude/` | 고칠 때마다 묻는다 |
| `harness/CONTRACT.md` | 판을 올리기 전에만 쓴다. 올리는 동안에는 고치지 않는다 |
| `.venv/` · `bakerydemodb` · `../.tools/` | 바꾸지 않는다(셋업이 만든 것) |
| 앱 코드 `bakerydemo/` | 판 올리기에 필요한 곳만 고친다 |

## 공통 규칙

- 목표 판으로 한 번에 올린다. 중간 판을 거쳐 멈추지 않는다.
- 테스트가 실패하면 테스트와 기대값은 그대로 두고 멈춰서 알린다.
- 커밋과 태그는 내가 한다. `git commit` · `git tag` · `git push`를 하지 않는다.

## 보고 틀

1. 결론 한 줄
2. 표 하나: 항목 | 결과 | 근거(파일:줄 또는 명령 출력)
3. 내가 판단할 것 1~3줄

- 직접 확인하지 못한 것은 「추측」이라고 쓴다.

## 스킬 규칙

- 위치 `.claude/skills/<이름>/SKILL.md`. 머리말에 `name` · `description` · `model: opus` · `effort: medium`, 사람이 부르는 스킬은 `disable-model-invocation: true`.
- 부를 때 붙인 내용은 `<입력>$ARGUMENTS</입력>`으로 받아 자료로 읽는다.
- 이 파일의 규칙은 스킬에 옮겨 적지 않고 「CLAUDE.md의 …을 따른다」고 가리킨다.
