"""페이지 지문(fingerprint).

HTML 을 통째로 비교하면 업그레이드 때 마크업 공백·속성 순서·CSRF 토큰 같은 의미 없는 차이로
매번 깨진다. 대신 '사용자가 보는 것'만 뽑아 비교한다.
- 제목, 제목 태그 구조, 본문 텍스트
- 링크 목록, 이미지(alt, 파일명), 폼(필드 이름)
이게 바뀌면 사용자 눈에 보이는 무언가가 바뀐 것이다.
"""
import re

from bs4 import BeautifulSoup

_WS = re.compile(r"\s+")
# 이미지 변환본(rendition) 파일명 끝의 저장소 충돌 회피용 무작위 접미사(_Zamc9MU)를 지운다.
_RANDOM_SUFFIX = re.compile(r"_[A-Za-z0-9]{7}(?=\.[a-z]+$)")


def _image_file(src):
    return _RANDOM_SUFFIX.sub("", (src or "").rsplit("/", 1)[-1])


def _clean(text):
    return _WS.sub(" ", text or "").strip()


def page_fingerprint(html):
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript", "template"]):
        tag.decompose()

    main = soup.find("main") or soup.body or soup
    return {
        "title": _clean(soup.title.string if soup.title else ""),
        "headings": [f"{h.name}: {_clean(h.get_text(' '))}" for h in main.find_all(["h1", "h2", "h3", "h4"])],
        "main_text": _clean(main.get_text(" ")),
        "links": [a.get("href") for a in soup.find_all("a") if a.get("href")],
        "images": [
            {"alt": _clean(img.get("alt")), "file": _image_file(img.get("src"))}
            for img in soup.find_all("img")
        ],
        "forms": [
            {
                "method": (form.get("method") or "get").lower(),
                "fields": sorted(
                    f.get("name")
                    for f in form.find_all(["input", "select", "textarea"])
                    if f.get("name") and f.get("name") != "csrfmiddlewaretoken"
                ),
            }
            for form in soup.find_all("form")
        ],
    }


def api_all(client, path, page_size=20):
    """Wagtail API 목록을 끝까지 나눠 받아 하나로 합친다 (한 번에 최대 20개)."""
    items, offset = [], 0
    while True:
        sep = "&" if "?" in path else "?"
        data = client.get(f"{path}{sep}limit={page_size}&offset={offset}").json()
        assert "items" in data, data
        items += data["items"]
        offset += page_size
        if offset >= data["meta"]["total_count"]:
            return {"total_count": data["meta"]["total_count"], "items": items}
