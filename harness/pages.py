"""하네스가 검사할 URL 목록.

공개 페이지 목록은 샘플 데이터 파일(bakerydemo.json)에서 수집 시점에 읽는다.
이 파일은 업그레이드로 바뀌지 않으므로 기준이 흔들리지 않는다.

관리자 URL 은 Wagtail 버전에 따라 경로가 바뀔 수 있다(예: modeladmin → snippets).
그때는 이 파일의 ADMIN_URLS 만 고치고, 커밋 메시지에 '같은 화면, 새 경로'임을 적는다.
"""
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
FIXTURE = REPO_ROOT / "bakerydemo" / "base" / "fixtures" / "bakerydemo.json"
SITE_ROOT_PATH = "/home/"


def _load_fixture():
    with FIXTURE.open(encoding="utf-8") as fh:
        return json.load(fh)


def live_page_urls():
    """사이트 루트 아래 발행된 모든 페이지의 공개 URL."""
    urls = []
    for obj in _load_fixture():
        if obj["model"] != "wagtailcore.page":
            continue
        fields = obj["fields"]
        path = fields["url_path"]
        if fields["live"] and path.startswith(SITE_ROOT_PATH):
            urls.append("/" + path[len(SITE_ROOT_PATH):])
    return sorted(urls)


def blog_tags():
    return sorted(o["fields"]["name"] for o in _load_fixture() if o["model"] == "taggit.tag")


# 페이지 트리 밖의 공개 URL.
EXTRA_PUBLIC_URLS = [
    *[f"/blog/tags/{tag}/" for tag in blog_tags()],
    "/search/",
    "/search/?q=bread",
    "/search/?q=london",
    "/sitemap.xml",
]

API_URLS = [
    "/api/v2/pages/",
    "/api/v2/pages/?type=breads.BreadPage&fields=*",
    "/api/v2/images/",
    "/api/v2/documents/",
]

ADMIN_URLS = [
    "/admin/",
    "/admin/pages/",
    "/admin/pages/60/",  # 홈 아래 페이지 목록
    "/admin/images/",
    "/admin/documents/",
    "/admin/snippets/",
    "/admin/users/",
    "/admin/forms/",
    "/admin/reports/site-history/",
    # wagtail_hooks.py 메뉴의 모델 5개. modeladmin 주소(/admin/base/people/ 등)는 Wagtail 6.0 에서
    # modeladmin 과 함께 사라지므로, 2.16 과 새 버전 모두에 있는 스니펫 목록 주소로 확인한다. (gap.md A11)
    "/admin/snippets/base/people/",
    "/admin/snippets/base/footertext/",
    "/admin/snippets/breads/breadingredient/",
    "/admin/snippets/breads/breadtype/",
    "/admin/snippets/breads/country/",
    "/django-admin/",
]
