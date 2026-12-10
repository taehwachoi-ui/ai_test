"""실제 브라우저(Chromium)로 메뉴 확인.

실제 DB 의 복사본으로 개발 서버를 따로 띄운다 (실제 DB 는 건드리지 않는다).
- 넓은 화면: 위 메뉴가 보이고, 메뉴로 각 화면에 간 뒤 로고로 홈에 돌아온다.
- 좁은 화면: 메뉴가 숨어 있다가 ☰ 단추를 누르면 열리고, 메뉴 링크로 이동한다.
이 파일은 마지막에 실행되도록 이름 순서를 7 로 둔다 (Playwright 의 이벤트 루프가 Django DB 테스트와 겹치지 않게).
"""
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest

pytestmark = pytest.mark.browser

REPO_ROOT = Path(__file__).resolve().parent.parent


def _free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="module")
def server(tmp_path_factory):
    db_copy = tmp_path_factory.mktemp("db") / "bakerydemodb"
    shutil.copy(REPO_ROOT / "bakerydemodb", db_copy)
    port = _free_port()
    env = {**os.environ, "HARNESS_DB_COPY": str(db_copy), "PYTHONWARNINGS": "ignore"}
    proc = subprocess.Popen(
        [sys.executable, "manage.py", "runserver", f"127.0.0.1:{port}", "--noreload",
         "--settings=harness.settings"],
        cwd=REPO_ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    base = f"http://127.0.0.1:{port}"
    try:
        for _ in range(60):
            try:
                urllib.request.urlopen(base + "/", timeout=2)
                break
            except OSError:
                time.sleep(0.5)
        else:
            pytest.fail("개발 서버가 뜨지 않았다")
        yield base
    finally:
        proc.terminate()
        proc.wait(timeout=10)


@pytest.fixture(scope="module")
def browser():
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


def _menu_hrefs(page):
    return page.eval_on_selector_all("#main-navigation a[href]", "els => els.map(e => e.getAttribute('href'))")


def test_desktop_menu_reaches_every_section(server, browser):
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.goto(server + "/")
    nav = page.locator("#main-navigation")
    assert nav.is_visible()
    hrefs = _menu_hrefs(page)
    assert len(hrefs) >= 4, hrefs
    for href in hrefs:
        page.goto(server + "/")
        page.locator(f"#main-navigation a[href='{href}']").first.click()
        page.wait_for_load_state()
        assert page.url == server + href
        page.locator("a.logo").click()
        page.wait_for_load_state()
        assert page.url == server + "/"
    page.close()


def test_mobile_hamburger_opens_menu(server, browser):
    page = browser.new_page(viewport={"width": 375, "height": 800})
    page.goto(server + "/")
    nav = page.locator("#main-navigation")
    toggle = page.locator("button.navbar-toggle")
    assert toggle.is_visible(), "좁은 화면에 ☰ 단추가 없다"
    assert not nav.is_visible(), "좁은 화면에서 메뉴가 처음부터 열려 있다"

    toggle.click()
    nav.wait_for(state="visible", timeout=3000)
    hrefs = _menu_hrefs(page)
    target = hrefs[0]
    page.locator(f"#main-navigation a[href='{target}']").first.click()
    page.wait_for_load_state()
    assert page.url == server + target
    page.close()
