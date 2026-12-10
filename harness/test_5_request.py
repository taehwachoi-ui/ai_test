"""notes/request.md '유지할 기능' 항목별 확인.

다른 층(골든 스냅샷 등)이 이미 덮는 내용도, 요청서와 1:1 로 읽히도록 여기서 명시적으로 확인한다.
메뉴의 ☰ 단추는 test_7_browser.py, DB 데이터는 test_6_data.py 가 맡는다.
"""
import re

import pytest
from bs4 import BeautifulSoup

from harness.pages import live_page_urls

pytestmark = [pytest.mark.request, pytest.mark.django_db]


def _soup(client, url):
    response = client.get(url)
    assert response.status_code == 200, url
    return BeautifulSoup(response.content.decode("utf-8"), "html.parser")


def _main_links(soup, prefix):
    hrefs = [a["href"] for a in soup.find("main").find_all("a", href=True)]
    return list(dict.fromkeys(h for h in hrefs if re.fullmatch(prefix + r"[\w-]+/", h)))


# 메뉴 -----------------------------------------------------------------------
def test_menu_reaches_every_section(client, snapshot):
    """홈과 위 메뉴로 모든 화면에 간다: 모든 페이지에 홈 링크와 같은 위 메뉴가 있고, 메뉴 링크가 모두 열린다."""
    menus = set()
    for url in live_page_urls():
        soup = _soup(client, url)
        assert soup.find("a", class_="logo", href="/"), f"{url}: 홈 링크 없음"
        nav = soup.find(id="main-navigation")
        assert nav, f"{url}: 위 메뉴 없음"
        menus.add(tuple(a["href"] for a in nav.find_all("a", href=True)))
    assert len(menus) == 1, "페이지마다 위 메뉴가 다르다"
    menu = list(menus.pop())
    for href in menu:
        assert client.get(href).status_code == 200, href
    assert menu == snapshot


# 블로그 ---------------------------------------------------------------------
def test_blog_list_order(client, snapshot):
    assert _main_links(_soup(client, "/blog/"), "/blog/") == snapshot


def test_blog_tag_filter_shows_only_tagged_posts(client):
    from bakerydemo.blog.models import BlogPage

    tags = sorted({t.slug for p in BlogPage.objects.live() for t in p.tags.all()})
    assert tags
    for tag in tags:
        expected = sorted(p.url for p in BlogPage.objects.live().filter(tags__slug=tag))
        shown = sorted(_main_links(_soup(client, f"/blog/tags/{tag}/"), "/blog/"))
        assert shown == expected, f"태그 {tag}"


# 빵 -------------------------------------------------------------------------
def test_every_bread_shows_origin_and_type(client):
    from bakerydemo.breads.models import BreadPage

    breads = BreadPage.objects.live()
    assert breads.count() == 11
    for bread in breads:
        text = _soup(client, bread.url).find("main").get_text(" ")
        assert bread.origin and str(bread.origin) in text, f"{bread.slug}: 원산지"
        assert bread.bread_type and str(bread.bread_type) in text, f"{bread.slug}: 종류"


# 매장 -----------------------------------------------------------------------
STATUS_TEXTS = ("This location is currently open", "Sorry, this location is currently closed")


def test_every_location_shows_hours_and_status(client, snapshot):
    from bakerydemo.locations.models import LocationPage

    statuses = {}
    for location in LocationPage.objects.live().order_by("slug"):
        main = _soup(client, location.url).find("main")
        text = " ".join(main.get_text(" ").split())
        assert "Opening hours" in text, f"{location.slug}: 영업시간"
        assert len(main.find_all("time", class_="location-time")) == location.hours_of_operation.count()
        status = [s for s in STATUS_TEXTS if s in text]
        assert len(status) == 1, f"{location.slug}: 영업 상태 문구"
        statuses[location.slug] = status[0]
    assert statuses == snapshot  # 2022-04-13(수) 10:00 고정 시각 기준


def test_location_shows_closed_status_at_night(client, monkeypatch):
    """영업시간 밖(수요일 23:30)에는 '영업 종료' 문구가 보인다."""
    import datetime as dt

    import bakerydemo.locations.models as location_models
    from bakerydemo.locations.models import LocationPage

    class _Night(dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return dt.datetime(2022, 4, 13, 23, 30)

    monkeypatch.setattr(location_models, "datetime", _Night)
    for location in LocationPage.objects.live():
        text = " ".join(_soup(client, location.url).find("main").get_text(" ").split())
        assert STATUS_TEXTS[1] in text, location.slug


# 검색 -----------------------------------------------------------------------
@pytest.mark.parametrize("label", ["blog.BlogPage", "breads.BreadPage", "locations.LocationPage"])
def test_search_finds_each_kind(client, label):
    from django.apps import apps

    target = apps.get_model(label).objects.live().order_by("pk").first()
    soup = _soup(client, f"/search/?q={target.title}")
    hrefs = [a["href"] for a in soup.find("main").find_all("a", href=True)]
    assert target.url in hrefs, f"'{target.title}' 검색 결과에 {target.url} 없음"


# 문의 -----------------------------------------------------------------------
def test_contact_shows_thank_you(client):
    from bakerydemo.base.models import FormPage

    page = FormPage.objects.get()
    form = _soup(client, page.url).find("main").find("form")
    data = {}
    for field in form.find_all(["input", "select", "textarea"]):
        name = field.get("name")
        if not name or name == "csrfmiddlewaretoken":
            continue
        if field.name == "select":
            data[name] = [o["value"] for o in field.find_all("option") if o.get("value")][0]
        else:
            data[name] = "harness@example.com" if field.get("type") == "email" else "harness"
    response = client.post(page.url, data)
    assert response.status_code == 200
    thank_you = BeautifulSoup(page.thank_you_text, "html.parser").get_text(" ").split()
    assert thank_you, "감사 문구가 비어 있다"
    shown = BeautifulSoup(response.content.decode("utf-8"), "html.parser").get_text(" ").split()
    assert " ".join(thank_you) in " ".join(shown)


# keep.md 보강 항목 ------------------------------------------------------------
def test_header_search_box_goes_to_results(client):
    """머리글 검색창(action=/search, name=q)으로 보내면 검색 결과 화면이 뜬다."""
    form = _soup(client, "/").find("form", class_="search")
    assert form["action"] == "/search" and form.find("input", attrs={"name": "q"})
    response = client.get(form["action"], {"q": "bread"}, follow=True)
    assert response.status_code == 200
    assert "/breads/" in response.content.decode("utf-8")


def test_404_page_content(client, snapshot):
    from harness.fingerprint import page_fingerprint

    response = client.get("/no-such-page/")
    assert response.status_code == 404
    assert page_fingerprint(response.content.decode("utf-8")) == snapshot


def test_location_page_has_google_map(client):
    """지도 자체는 외부 API 키가 필요해 그리지 않고, 지도 자리와 지도 스크립트가 있는지만 본다."""
    from bakerydemo.locations.models import LocationPage

    for location in LocationPage.objects.live():
        soup = _soup(client, location.url)
        assert soup.find(id="map"), location.slug
        scripts = [s.get("src", "") for s in soup.find_all("script")]
        assert any("maps.googleapis.com/maps/api/js?key=" in s for s in scripts), location.slug


def test_search_no_results_message(client, snapshot):
    main = _soup(client, "/search/?q=zzqxnothing").find("main")
    assert " ".join(main.get_text(" ").split()) == snapshot


def test_contact_required_field_errors(client, snapshot):
    from wagtail.contrib.forms.models import FormSubmission

    before = FormSubmission.objects.count()
    response = client.post("/contact-us/", {})
    assert response.status_code == 200
    assert FormSubmission.objects.count() == before
    main = BeautifulSoup(response.content.decode("utf-8"), "html.parser").find("main")
    assert " ".join(main.get_text(" ").split()) == snapshot


@pytest.mark.parametrize("url", ["/api/v2/images/", "/api/v2/documents/"])
def test_api_images_documents_values(client, snapshot, url):
    from harness.fingerprint import api_all

    assert api_all(client, url) == snapshot
