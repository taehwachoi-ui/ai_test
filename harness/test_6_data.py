"""실제 DB(bakerydemodb)의 페이지와 이미지가 그대로인가.

다른 층은 샘플 데이터 파일로 만든 테스트 DB 를 쓴다. 이 층만 실제 개발 DB 파일을
'읽기 전용'으로 열어 본다. 업그레이드 때 이 DB 에 마이그레이션을 적용한 뒤에도
페이지·이미지 목록과 이미지 파일이 같아야 한다.
"""
import sqlite3
from pathlib import Path

import pytest

pytestmark = pytest.mark.data

REPO_ROOT = Path(__file__).resolve().parent.parent
DB_FILE = REPO_ROOT / "bakerydemodb"
MEDIA_DIR = REPO_ROOT / "bakerydemo" / "media"


@pytest.fixture(scope="module")
def db():
    assert DB_FILE.exists(), f"실제 DB 가 없다: {DB_FILE}"
    conn = sqlite3.connect(f"file:{DB_FILE.as_posix()}?mode=ro", uri=True)
    yield conn
    conn.close()


def test_pages(db, snapshot):
    rows = db.execute(
        """
        SELECT p.id, p.path, p.url_path, p.slug, p.title, p.live, ct.app_label || '.' || ct.model
        FROM wagtailcore_page p JOIN django_content_type ct ON ct.id = p.content_type_id
        ORDER BY p.path
        """
    ).fetchall()
    assert len(rows) == 31
    assert [list(r) for r in rows] == snapshot


def test_images(db, snapshot):
    rows = db.execute(
        "SELECT id, title, file, width, height FROM wagtailimages_image ORDER BY id"
    ).fetchall()
    assert len(rows) == 37
    assert [list(r) for r in rows] == snapshot


def test_image_files_exist(db):
    missing = [f for (f,) in db.execute("SELECT file FROM wagtailimages_image") if not (MEDIA_DIR / f).exists()]
    assert missing == []
