# AGENTS.md — bakerydemo 현대화 작업 규칙

이 파일은 이 저장소에서 일하는 모든 AI 에이전트(Claude Code 포함)가 따르는 규칙이다.
Claude Code 는 `CLAUDE.md` 를 통해 이 파일을 읽는다.

## 1. 목적과 범위
- 2022-04 에 멈춘 Wagtail bakerydemo 를 **보안 목적**으로 현대화한다.
- 목표: 지원되는 버전으로 올리고 알려진 취약점을 없앤다. **기능 추가·리디자인·리팩터링은 하지 않는다.**
- 사용자에게 보이는 동작은 업그레이드 전과 같아야 한다. 이를 `harness/` 가 지킨다.

## 2. 판단은 사용자가 한다 (최우선 규칙)
- 결정이 필요한 지점에 오면 **멈추고 먼저 사용자에게 묻는다.** 에이전트가 정하고 나중에 알리지 않는다.
- 판단이 필요한 예:
  - 테스트·스냅샷이 깨졌을 때 '정당한 변화'로 받아들일지, 코드를 고칠지
  - 레거시 결함(xfail)을 고칠지, 그대로 둘지
  - 업그레이드 단계·버전 선택, 패키지 교체·제거
  - 파일·폴더 위치, 저장소 구조 변경
  - commit, push, 원격 이력 처리, 외부 서비스로 무언가 보내는 일
  - 보안 점검에서 나온 항목을 허용할지
- 묻고 답을 받으면 **`history.md` 에 질문과 사용자 답변을 기록한다** (형식은 history.md 상단 참고).
- 사용자의 답이 없으면 그 일은 진행하지 않는다. 판단이 필요 없는 다른 일만 계속한다.

## 3. 명령어 (Windows, 저장소 루트 기준)
```bash
# 앱 실행
.venv/Scripts/python.exe manage.py runserver 8000

# 하네스 도구 설치
uv pip install --python .venv/Scripts/python.exe -r harness/requirements.txt

# 하네스 실행 (1~4층)
.venv/Scripts/python.exe -m pytest harness

# 보안 점검 (5층) — 결과를 harness/baseline/pip-audit.txt 와 비교
.venv/Scripts/python.exe -m pip_audit -r harness/baseline/app-packages.txt --no-deps --disable-pip
```
자세한 하네스 설명은 `harness/README.md`.

## 4. 작업 규칙
- **한 커밋 = 한 업그레이드 단계.** 여러 단계를 한 커밋에 섞지 않는다.
- 업그레이드 **전과 후 모두** 하네스가 녹색이어야 커밋한다.
- **테스트를 통과시키려고 테스트·스냅샷을 고치지 않는다.**
  스냅샷 갱신(`--snapshot-update`)은 사용자가 diff 를 보고 승인한 뒤에만 하고, 커밋 메시지에 무엇이 왜 바뀌었는지 적는다.
- 하네스를 Wagtail/Django 버전 차이에 맞추는 수정(import 경로, 관리자 주소 등 '같은 것을 새 방식으로 확인')은
  에이전트가 추천안대로 직접 고치고 커밋 메시지와 history.md 로 보고한다. (2026-12-10 사용자 결정)
  단, 확인하는 내용을 줄이거나 기대값(스냅샷)을 바꾸는 수정은 여전히 먼저 묻는다.
- 업그레이드 단계마다 `harness/baseline/app-packages.txt` 와 `pip-audit.txt` 를 갱신해 취약점 수 변화를 남긴다.
- 강제 push 금지. 비밀값(.env, 토큰, 키) 커밋 금지.
- 커밋 메시지는 한국어로, 무엇을·왜 바꿨는지 적는다.

## 5. 업그레이드 로드맵
Wagtail 이 지원하는 Django 범위가 정해져 있으므로 둘을 묶어 LTS 단위로 이동한다.
각 단계의 정확한 지원 범위는 착수할 때 공식 릴리스 노트로 확인하고, 단계 선택은 사용자에게 묻는다.

- [x] 0단계 — 기준선: 레거시(Wagtail 2.16 / Django 4.0 / Python 3.10) 그대로 하네스 녹색
- [ ] 1단계 — Wagtail 4.1 LTS / Django 4.1
- [ ] 2단계 — Wagtail 5.2 LTS / Django 4.2 LTS
- [ ] 3단계 — Wagtail 6.3 LTS / Django 4.2~5.1 (modeladmin 분리 등 큰 변화)
- [ ] 4단계 — 최신 Wagtail LTS / Django 5.2 LTS / Python 3.12+
- [ ] 마무리 — 의존성 잠금(pip-tools), 운영용 패키지(requirements/production.txt) 정리

## 6. 완료 기준
- 하네스 전부 녹색 (기준선의 xfail 은 해결되었거나, 사용자가 유지하기로 결정)
- `pip-audit` 취약점 0
- `manage.py check --deploy` 경고 해소 (운영 설정 기준)

## 7. 레거시 기준선의 알려진 결함 (harness 에서 strict xfail)
- `blog` 앱에 마이그레이션되지 않은 모델 변경이 있다.
- `templates/tags/sidebar_menu.html` 은 쓰이지 않으며 정의되지 않은 필터를 쓴다.
