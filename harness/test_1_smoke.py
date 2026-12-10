"""1층 스모크: 모든 URL 이 살아 있는가."""
import pytest

from harness.pages import ADMIN_URLS, API_URLS, EXTRA_PUBLIC_URLS, live_page_urls

pytestmark = [pytest.mark.smoke, pytest.mark.django_db]


@pytest.mark.parametrize("url", live_page_urls() + EXTRA_PUBLIC_URLS)
def test_public_url_ok(client, url):
    response = client.get(url)
    assert response.status_code == 200, f"{url} -> {response.status_code}"


@pytest.mark.parametrize("url", API_URLS)
def test_api_url_ok(client, url):
    response = client.get(url)
    assert response.status_code == 200, f"{url} -> {response.status_code}"
    assert response["Content-Type"].startswith("application/json")


@pytest.mark.parametrize("url", ADMIN_URLS)
def test_admin_url_ok(admin_client, url):
    response = admin_client.get(url)
    assert response.status_code == 200, f"{url} -> {response.status_code}"


def test_admin_requires_login(client):
    response = client.get("/admin/")
    assert response.status_code == 302
    assert "/admin/login/" in response["Location"]


def test_blog_tag_index_redirects_to_blog(client):
    """태그 없는 /blog/tags/ 는 블로그 목록으로 돌려보낸다 (레거시 동작)."""
    response = client.get("/blog/tags/")
    assert response.status_code == 302
    assert response["Location"] == "/blog/"


def test_unknown_url_is_404(client):
    assert client.get("/no-such-page/").status_code == 404


def test_every_page_edit_screen_opens(admin_client):
    """페이지 종류별 관리자 편집 화면(패널 정의)이 깨지지 않았는가."""
    from wagtail.core.models import Page

    seen = set()
    for page in Page.objects.filter(depth__gte=2).specific():
        model = type(page).__name__
        if model in seen:
            continue
        seen.add(model)
        response = admin_client.get(f"/admin/pages/{page.pk}/edit/")
        assert response.status_code == 200, f"edit {model}({page.pk}) -> {response.status_code}"
    assert len(seen) == 10, sorted(seen)
