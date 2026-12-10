# 유지할 기능 — Wagtail 8.1 · Django 6 · Python 3.12 업그레이드 후에도 그대로여야 한다

범위: 유저가 쓰는 화면과 외부 연동 API. (관리자 화면은 제외)
각 항목 옆은 그것을 확인하는 하네스 테스트다. 실행: `.venv/Scripts/python.exe -m pytest harness`

## 공통 (모든 페이지)
- [ ] 로고를 누르면 홈으로 간다 — `test_5_request::test_menu_reaches_every_section`, `test_7_browser`
- [ ] 위 메뉴(빵 · 매장 · 블로그 · 갤러리 · 문의 · 소개)로 모든 화면에 간다 — `test_5_request::test_menu_reaches_every_section`, `test_7_browser::test_desktop_menu_reaches_every_section`
- [ ] 좁은 화면에서 ☰ 단추로 메뉴가 열린다 — `test_7_browser::test_mobile_hamburger_opens_menu`
- [ ] 머리글 검색창으로 검색 결과 화면에 간다 — `test_5_request::test_header_search_box_goes_to_results`
- [ ] 경로 표시(breadcrumb), 바닥글 문구와 링크 — `test_2_golden::test_page_fingerprint`
- [ ] 없는 주소는 404 화면 — `test_1_smoke::test_unknown_url_is_404`, `test_5_request::test_404_page_content`

## 홈 `/`
- [ ] 큰 배경 이미지 · 소개 문구 · 행동 유도(CTA) 링크 — `test_2_golden::test_page_fingerprint[/]`
- [ ] 홍보 영역(이미지 · 제목 · 문구) — 〃
- [ ] 추천 영역 3개(하위 페이지 4 · 3 · 6개) — 〃

## 블로그 `/blog/`
- [ ] 글 목록 순서가 그대로, 글마다 날짜와 저자 — `test_5_request::test_blog_list_order`, `test_2_golden`
- [ ] 태그를 누르면 그 태그의 글만 남는다 — `test_5_request::test_blog_tag_filter_shows_only_tagged_posts`
- [ ] 태그 없는 `/blog/tags/` 는 `/blog/` 로 넘어간다 — `test_1_smoke::test_blog_tag_index_redirects_to_blog`
- [ ] 글 상세: 큰 이미지 · 저자 사진과 이름 · 본문 블록 · 태그 목록 — `test_2_golden::test_page_fingerprint[/blog/…]`

## 빵 `/breads/`
- [ ] 빵 목록(페이지 나눔) — `test_2_golden::test_page_fingerprint[/breads/]`
- [ ] 빵마다 원산지와 종류가 보인다 — `test_5_request::test_every_bread_shows_origin_and_type`
- [ ] 빵마다 재료가 보인다 — `test_2_golden::test_page_fingerprint[/breads/…]`

## 매장 `/locations/`
- [ ] 매장 목록과 Google 지도 링크 — `test_2_golden::test_page_fingerprint[/locations/]`
- [ ] 영업시간과 영업 상태 문구(열림 / 닫힘) — `test_5_request::test_every_location_shows_hours_and_status`, `test_location_shows_closed_status_at_night`
- [ ] 매장 상세의 지도 자리와 지도 스크립트 — `test_5_request::test_location_page_has_google_map` (지도 자체는 API 키가 필요해 그리지 않는다)

## 갤러리 `/gallery/` · 소개 `/about/`
- [ ] 갤러리 이미지 목록, 소개 본문 — `test_2_golden::test_page_fingerprint`

## 검색 `/search/?q=`
- [ ] 맞는 블로그 글 · 빵 · 매장이 나온다 — `test_5_request::test_search_finds_each_kind`
- [ ] 결과가 없으면 "No results found" — `test_5_request::test_search_no_results_message`

## 문의 `/contact-us/`
- [ ] 폼 항목: 제목 · 이름 · 이메일 · 문의 목적(선택) · 본문 — `test_2_golden::test_page_fingerprint[/contact-us/]`
- [ ] 보내면 감사 화면이 뜨고 제출 내역이 저장된다 — `test_5_request::test_contact_shows_thank_you`, `test_2_golden::test_contact_form_submission`
- [ ] 필수 항목을 비우면 오류가 보이고 저장되지 않는다 — `test_5_request::test_contact_required_field_errors`

## 외부 연동 API `/api/v2/`
- [ ] `/api/v2/pages/` 목록과 `/api/v2/pages/<id>/` 상세의 항목 이름과 값 — `test_2_golden::test_api_page_listing_values`, `test_api_page_values`
- [ ] 필터 · 필드 지정(`?type=breads.BreadPage&fields=*`) — `test_1_smoke::test_api_url_ok`
- [ ] `/api/v2/images/`, `/api/v2/documents/` 의 항목 이름과 값 — `test_5_request::test_api_images_documents_values`
- [ ] `/sitemap.xml` 주소 목록 — `test_2_golden::test_sitemap_locations`

## 데이터
- [ ] 실제 DB 의 페이지 31개 · 이미지 37개와 이미지 파일 — `test_6_data`
