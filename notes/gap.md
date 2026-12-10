# 업그레이드 격차 — Wagtail 2.16 / Django 4.0 / Python 3.10 → Wagtail 8.1 / Django 6 / Python 3.12

작성: 2026-12-10. 아무것도 고치기 전 상태(커밋 f829c2b)를 코드에서 직접 확인했다.
각 기능이 '몇 버전에서 제거됐다'는 내용은 에이전트의 지식 기준이므로, 착수할 때 공식 릴리스 노트로 다시 확인한다.
특히 Wagtail 8.1 의 Django 6 지원 여부는 아직 확인하지 않았다. (Django 6 은 Python 3.12 이상이 필요해 Python 목표와는 맞다.)

- A = 올리기를 막는 것 (설치·실행·셋업 실패)
- B = 올리면 `notes/keep.md` 의 기능이 깨질 수 있는 것
- 경로는 앱 패키지 `bakerydemo/` 기준이다 (`harness/`, `requirements/`, `runtime.txt`, `Dockerfile` 은 저장소 루트).

## A. 올리기를 막는 것
| # | 문제 | 근거(파일:줄) | 영향받는 keep 항목 | 풀렸는지 확인하는 방법 |
|---|---|---|---|---|
| A1 | 버전 고정이 목표 버전 설치를 막음 | `requirements/base.txt:1-5` (Django<4.1, wagtail<2.17, debug-toolbar<4, wagtailfontawesome<1.2) | 전체 | `uv pip install -r requirements/base.txt` 후 `python -c "import django,wagtail;print(django.__version__,wagtail.__version__)"` 결과가 6.x / 8.1.x |
| A2 | Python 버전이 3.10과 3.9로 적혀 있음 | `runtime.txt:1` (3.10.2), `Dockerfile:1` (python:3.9-slim) | 전체 | `.venv/Scripts/python.exe --version` 결과가 3.12.x, 두 파일 모두 3.12 |
| A3 | `wagtail.core` 모듈이 Wagtail 5.0 에서 제거됨 | `urls.py:9`, `settings/base.py:60`, `base/models.py:16-17`, `base/blocks.py:3`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `base/templatetags/navigation_tags.py:3`, `search/views.py:5`, `base/management/commands/load_initial_data.py:8` | 전체 (서버가 뜨지 않음) | `python manage.py check` 통과, `grep -rn "wagtail.core" bakerydemo` 결과 0건 |
| A4 | 편집 패널 import 가 5.0 에서 제거됨 (`edit_handlers`, `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`) | `base/models.py:8-19`, `blog/models.py:13,16,18`, `breads/models.py:7-8,14`, `locations/models.py:10,13` | 전체 (import 오류) | `manage.py check` 통과, `grep -rn "edit_handlers\|ChooserPanel\|StreamFieldPanel" bakerydemo` 결과 0건 |
| A5 | `modeladmin` 이 6.0 에서 제거됨 | `settings/base.py:57`, `base/wagtail_hooks.py:1-2,71-72` | 전체 (앱 로딩 실패) | `manage.py check` 통과, 관리자 메뉴에 'Bread Categories' 와 'Bakery Misc' 가 보임 |
| A6 | `wagtailfontawesome` 이 오래됐고 `pkg_resources` 를 씀. Python 3.12 가상환경에는 setuptools 가 기본 설치되지 않아 import 오류 가능 | `settings/base.py:65`, `templates/includes/head.html:30`, 테스트 경고(`wagtailfontawesome/wagtail_hooks.py:2`) | 바닥글 아이콘(`templates/includes/footer.html:9-27`), 경로 표시의 홈 아이콘(`templates/tags/breadcrumbs.html:11`) | `manage.py check` 통과, 브라우저에서 바닥글의 GitHub·Twitter 아이콘과 경로 표시의 집 아이콘이 보임 |
| A7 | `wagtail.search.models.Query` 가 5.0 에서 `search_promotions` 로 이동함 | `search/views.py:6,38,41` | 검색 | `pytest harness -k search` 통과, `/search/?q=bread` 가 200 |
| A8 | 샘플 데이터 파일이 새 모델과 맞지 않음: `wagtailsearch.query` 모델 이동, `grouppagepermission.permission_type` 필드 변경(5.1) | `base/fixtures/bakerydemo.json:1142`, `:1458` | 셋업, 하네스 전체(테스트 DB 를 이 파일로 만듦) | 빈 DB 에서 `manage.py migrate && manage.py load_initial_data` 가 오류 없이 끝남 |
| A9 | debug-toolbar <4 가 Django 6 과 맞지 않음 | `settings/base.py:66,78`, `urls.py:5,24` | 전체 | `manage.py check` 통과, `pytest harness -m integrity` 통과 |
| A10 | Pillow 9.5 에는 Python 3.12 용 배포판이 없고, Willow 가 쓰는 `ANTIALIAS` 는 Pillow 10 에서 제거됨 | 설치된 pillow 9.5.0, 테스트 경고(`willow/plugins/pillow.py:67`) | 모든 이미지(홈, 갤러리, 빵, 블로그) | 설치 성공, `pytest harness -m golden` 통과(이미지 파일명 비교 포함) |
| A11 | 하네스 자체가 `wagtail.core` 와 modeladmin 관리자 주소를 씀 | `harness/test_1_smoke.py:47`, `harness/test_2_golden.py:29`, `harness/test_3_structure.py:10,21`, `harness/pages.py:66-70` | 검증 수단 | `pytest harness` 가 import 오류 없이 수집됨. **해결(2026-12-10)**: `harness/compat.py` 로 두 경로 모두 지원, 관리자 주소는 양쪽에 있는 `/admin/snippets/…` 로 교체 |

## B. 올리면 keep.md 기능이 깨질 수 있는 것
| # | 문제 | 근거(파일:줄) | 영향받는 keep 항목 | 풀렸는지 확인하는 방법 |
|---|---|---|---|---|
| B1 | StreamField 저장 방식이 텍스트에서 JSON 으로 바뀜. 마이그레이션 중 본문 데이터가 바뀔 위험 | `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142` | 데이터, 블로그 본문 블록, API 값 | `pytest harness -m data`, `pytest harness -k "fingerprint or api_page_values"` 통과 |
| B2 | Wagtail API v2 응답 형식이 버전마다 바뀔 수 있음 (meta 항목, 리치텍스트 표현) | `api.py:1-15`, `harness/__snapshots__/test_2_golden.ambr` | 외부 연동 API | `pytest harness -k api` 통과. 실패하면 diff 로 무엇이 바뀌었는지 확인 |
| B3 | DB 검색 백엔드가 바뀌어 결과와 순서가 달라질 수 있음 | `settings/base.py:179-183`, `search/views.py:17-35` | 검색 | `pytest harness -k search` 통과, 브라우저에서 `bread`, `london` 검색 |
| B4 | Django 5 이후 폼 렌더링과 오류 표시가 바뀜 | `templates/base/form_page.html:29-45` | 문의 (필수 항목 오류, 감사 화면) | `pytest harness -k contact` 통과, 빈 폼을 보내면 오류가 보임 |
| B5 | blog 앱에 빠진 마이그레이션이 있어(알려진 결함) 올릴 때 함께 생성됨 | `blog/models.py`, `harness/test_4_integrity.py` 의 xfail | 블로그 목록 순서·날짜 | `manage.py makemigrations --check` 통과. 이때 하네스의 xfail 이 XPASS 로 바뀌어 알려 줌 |
| B6 | 메뉴와 사이트 찾기에 쓰는 API (`Site.find_for_request`, `show_in_menus`) | `base/templatetags/navigation_tags.py:17,41-56` | 메뉴, ☰ 메뉴 | `pytest harness -m browser` 통과 |
| B7 | 운영 설정: `STATICFILES_STORAGE`, `DEFAULT_FILE_STORAGE` 가 Django 5.1 에서 제거됨. 오류 없이 무시되어 운영에서 정적 파일과 이미지 저장 위치가 조용히 바뀜 | `settings/production.py:92,101,110` | 운영 환경의 모든 화면과 이미지 | `DJANGO_SETTINGS_MODULE=bakerydemo.settings.production` 으로 `manage.py check --deploy` 실행, 설정의 `STORAGES` 값 확인 |
| B8 | 운영 설정: Elasticsearch 5 백엔드와 `RequestsHttpConnection` 이 새 버전에서 없음 | `settings/production.py:50-54`, `requirements/production.txt:2` | 운영 환경의 검색 | `ELASTICSEARCH_ENDPOINT` 를 설정한 상태에서 `manage.py check` 통과 |
