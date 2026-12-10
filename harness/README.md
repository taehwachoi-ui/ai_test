# harness — 업그레이드 안전망

업그레이드 전(레거시)의 동작을 정답으로 기록해 두고, 업그레이드 후 같은지 자동으로 비교한다.

## 실행 (저장소 루트에서)
```bash
uv pip install --python .venv/Scripts/python.exe -r harness/requirements.txt
.venv/Scripts/python.exe -m pytest harness            # 전체
.venv/Scripts/python.exe -m pytest harness -m smoke   # 층별: smoke / golden / structure / integrity
```
기준선 결과: **214 passed, 2 xfailed** (약 50초).

## 5개 층
| 층 | 파일 | 확인하는 것 |
|---|---|---|
| 1 스모크 | `test_1_smoke.py` | 공개 페이지 31개·블로그 태그·검색·sitemap·API·관리자 화면이 200, 페이지 종류 10개 편집 화면, 로그인 리다이렉트, 404 |
| 2 골든 마스터 | `test_2_golden.py` | 페이지 '지문'(제목·헤딩·본문 텍스트·링크·이미지·폼 필드)이 스냅샷과 같은지, 문의 폼 제출 |
| 3 구조 | `test_3_structure.py` | 페이지 트리, 부모/자식 규칙, 콘텐츠 개수, 글 작성→발행 흐름, 비공개 처리, API 응답 필드 |
| 4 정합성 | `test_4_integrity.py` | `manage.py check`, 마이그레이션, 모든 템플릿 컴파일 |
| 5 보안 | `baseline/pip-audit.txt` | 알려진 취약점 목록 (pytest 밖에서 실행) |
| 요청서 | `test_5_request.py` | `notes/request.md` 유지할 기능 항목별: 메뉴·블로그 순서/태그·빵 원산지/종류·매장 영업시간/상태·검색·문의 감사 화면·필수 항목 오류, 검색창·결과 없음, 404, 지도 자리, images/documents API 값 (`notes/keep.md` 참고) |
| 실제 DB | `test_6_data.py` | 실제 `bakerydemodb` 를 읽기 전용으로 열어 페이지 31개·이미지 37개와 이미지 파일 존재 확인 |
| 브라우저 | `test_7_browser.py` | Chromium 으로 위 메뉴 이동, 좁은 화면 ☰ 단추 열림 (실제 DB 복사본으로 서버를 따로 띄움) |

외부 연동 API 는 `test_2_golden.py` 에서 페이지별 `/api/v2/pages/<id>/` 와 목록 응답의 항목 이름과 **값 전체**를 스냅샷으로 비교한다.
브라우저 시험 준비: `.venv/Scripts/python.exe -m playwright install chromium` (한 번)

## 구성
- `settings.py` — 개발 설정 + 미디어를 임시 폴더로(작업 폴더를 더럽히지 않음)
- `conftest.py` — 샘플 데이터(`load_initial_data`)를 세션당 1회 로드, 매장 영업 판정 시각을 2022-04-13 10:00 으로 고정
- `pages.py` — 검사할 URL 목록. 공개 페이지는 샘플 데이터 파일에서 읽는다.
- `fingerprint.py` — HTML → 사용자에게 보이는 것만 뽑은 지문. 마크업 공백·CSRF·변환 이미지 무작위 접미사는 무시
- `__snapshots__/` — 기준선 스냅샷 (syrupy)
- `baseline/` — 기준선 앱 패키지 목록과 pip-audit 결과

## 깨졌을 때
1. diff 를 읽는다.
2. 의도치 않은 변화면 앱 코드를 고친다.
3. 업그레이드로 인한 정당한 변화로 보이면 **사용자에게 묻고**, 승인되면
   `pytest harness --snapshot-update` 후 커밋 메시지에 이유를 적는다. (AGENTS.md 4장)

`xfail(strict=True)` 는 레거시의 알려진 결함이다. 고쳐지면 XPASS 로 실패하므로, 그때 표시를 지운다.
