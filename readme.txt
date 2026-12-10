BAKERYDEMO 분석 요약
====================

1. 개요
-------
- Wagtail CMS의 기능을 보여주기 위한 데모 프로젝트 (가상의 빵집 웹사이트).
- 실제 서비스용 시작 템플릿이 아니라, 개발자가 Wagtail 내부 구조와
  사용 패턴을 학습하기 위한 예제 코드이다.
- 이 저장소는 현대화(modernize) 실습용 "레거시 시작점"으로,
  원본 bakerydemo(64a1021, 2022-04-11)를 그대로 가져온 것이다.

2. 기술 스택 (requirements/base.txt, runtime.txt 기준)
------------------------------------------------------
- 언어      : Python 3.10.2
- 프레임워크: Django 4.0.x, Wagtail 2.16.x
- 기타 의존성: django-dotenv 1.4.1, wagtailfontawesome 1.1.x,
              django-debug-toolbar 3.x
- 운영 의존성(requirements/production.txt): uwsgi, psycopg2, whitenoise,
  boto3 / django-storages / google-cloud-storage, elasticsearch 5.5.3,
  django-redis 등
- 기본 DB   : SQLite (bakerydemodb 파일, 로컬에서 생성됨)
- 모든 핵심 의존성이 2022년 기준으로 고정되어 있어 현재는 지원 종료된
  버전이다. 이것이 현대화의 주된 대상이다.

3. 디렉터리 구조
----------------
bakerydemo/
  base/       공용 페이지/모델: HomePage, StandardPage, GalleryPage,
              FormPage(문의 폼), People, FooterText, StreamField 블록,
              wagtail_hooks, 샘플 데이터 fixture, 로드/초기화 관리 명령
  blog/       블로그: BlogIndexPage(라우터블 페이지, 태그 필터), BlogPage,
              태그, 저자(People) 연결
  breads/     빵 카탈로그: BreadsIndexPage, BreadPage, 스니펫(Country,
              BreadIngredient, BreadType)
  locations/  매장 정보: LocationsIndexPage, LocationPage, 영업시간
  search/     검색 뷰
  settings/   base / dev / production / local 설정 분리
  templates/  Django 템플릿 (base, blocks, includes 등)
  static/     CSS, JS, 폰트, 이미지
  api.py      Wagtail API v2 설정
  urls.py, wsgi.py
기타: manage.py, Dockerfile, docker-compose.yml, Vagrantfile, Procfile
      (Heroku), app.json, stellar.yaml, setup.cfg, contributing.md

4. 주요 기능 (Wagtail 학습 포인트)
----------------------------------
- 여러 앱으로 프로젝트를 나누는 방식
- Page 모델 상속과 컨텍스트 커스터마이징 (breads, locations)
- StreamField 블록을 이용한 본문 구성
- 스니펫(snippets)으로 분류, 국가, 재료 관리 (ManyToMany 관계 예시)
- RoutablePageMixin을 이용한 블로그 태그 라우팅
- wagtail_hooks로 관리자 화면 커스터마이징
- 다른 콘텐츠에서 사용된 이미지를 모으는 갤러리 페이지
- AbstractEmailForm 기반 문의 폼
- Wagtail API v2, 검색(기본 DB 검색 / Elasticsearch 선택)

5. 실행 방법 (요약)
-------------------
  python -m venv venv && venv\Scripts\activate
  pip install -r requirements.txt
  python manage.py migrate
  python manage.py load_initial_data
  python manage.py runserver
Docker(docker-compose.yml), Vagrant, Heroku(Procfile) 실행도 지원한다.
자세한 내용은 readme.md 참고.

6. 현대화 관점의 점검 포인트
----------------------------
- Python 3.10.2, Django 4.0, Wagtail 2.16은 모두 지원이 종료되었다.
  최신 LTS 버전으로 단계적 업그레이드가 필요하다.
- 요구사항 파일이 느슨하게 고정되어 있고(>=,<), 잠금 파일이 없다.
- 운영용 패키지(elasticsearch 5.5.3, boto3 1.9, dj-database-url 0.4,
  whitenoise 5.0 등)가 매우 오래되었다.
- 테스트 코드가 사실상 없다. 업그레이드 전에 특성화 테스트 추가를 권장한다.
- 샘플 미디어 이미지가 저장소에 포함되어 있다. (SQLite DB 파일은 로컬
  생성물이라 .gitignore로 제외된다.)
- uwsgi, Vagrant, Heroku 중심의 배포 구성은 점검 및 정리가 필요하다.

7. 라이선스
-----------
Torchbox Ltd 저작권, BSD 계열 라이선스 (LICENSE 파일 참고).
