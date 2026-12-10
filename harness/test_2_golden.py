"""2층 골든 마스터: 사용자에게 보이는 내용이 업그레이드 전과 같은가.

스냅샷은 __snapshots__/ 에 있다. 깨지면 diff 를 읽고 판단한다.
- 의도하지 않은 변화 → 코드를 고친다.
- 업그레이드로 인한 정당한 변화 → `pytest harness --snapshot-update` 후
  커밋 메시지에 무엇이 왜 바뀌었는지 적는다. (테스트를 통과시키려고 갱신하지 않는다.)
"""
import pytest
from bs4 import BeautifulSoup

from harness.fingerprint import api_all, page_fingerprint
from harness.pages import EXTRA_PUBLIC_URLS, live_page_urls

pytestmark = [pytest.mark.golden, pytest.mark.django_db]

GOLDEN_URLS = live_page_urls() + [u for u in EXTRA_PUBLIC_URLS if u != "/sitemap.xml"]


@pytest.mark.parametrize("url", GOLDEN_URLS)
def test_page_fingerprint(client, snapshot, url):
    response = client.get(url)
    assert response.status_code == 200
    assert page_fingerprint(response.content.decode("utf-8")) == snapshot


@pytest.mark.parametrize("url", live_page_urls())
def test_api_page_values(client, snapshot, url):
    """외부 연동 API: 페이지마다 /api/v2/pages/<id>/ 응답의 항목 이름과 값 전체."""
    from wagtail.core.models import Page

    page = Page.objects.get(url_path="/home" + url)
    response = client.get(f"/api/v2/pages/{page.pk}/")
    assert response.status_code == 200
    assert response.json() == snapshot


def test_api_page_listing_values(client, snapshot):
    """외부 연동 API: 목록 응답(기본 필드) 전체. 한 번에 최대 20개라 나눠 받는다."""
    assert api_all(client, "/api/v2/pages/") == snapshot


def test_sitemap_locations(client, snapshot):
    import re

    body = client.get("/sitemap.xml").content.decode("utf-8")
    assert sorted(re.findall(r"<loc>(.*?)</loc>", body)) == snapshot


def test_contact_form_submission(client, snapshot):
    """문의 폼 제출 → 감사 페이지, 제출 내역 저장."""
    from wagtail.contrib.forms.models import FormSubmission

    before = FormSubmission.objects.count()
    page = client.get("/contact-us/").content.decode("utf-8")
    form = BeautifulSoup(page, "html.parser").find("main").find("form")
    data = {}
    for field in form.find_all(["input", "select", "textarea"]):
        name = field.get("name")
        if not name or name == "csrfmiddlewaretoken":
            continue
        if field.name == "select":
            data[name] = [o.get("value") for o in field.find_all("option") if o.get("value")][0]
        elif field.get("type") == "email":
            data[name] = "harness@example.com"
        else:
            data[name] = "harness"
    response = client.post("/contact-us/", data)
    assert response.status_code == 200
    assert FormSubmission.objects.count() == before + 1
    assert page_fingerprint(response.content.decode("utf-8"))["main_text"] == snapshot
