"""4층 정합성: Django 시스템 체크, 마이그레이션, 템플릿."""
from io import StringIO
from pathlib import Path

import pytest
from django.core.management import call_command

pytestmark = pytest.mark.integrity

TEMPLATE_DIR = Path(__file__).resolve().parent.parent / "bakerydemo" / "templates"


@pytest.mark.django_db
def test_system_check():
    call_command("check", fail_level="WARNING", stdout=StringIO())


@pytest.mark.xfail(
    strict=True,
    reason="레거시 기준선: blog 앱에 마이그레이션되지 않은 모델 변경이 있다. "
    "업그레이드 중 해결되면 이 xfail 이 XPASS 로 실패하므로 표시를 지운다.",
)
def test_no_missing_migrations():
    call_command("makemigrations", "--check", "--dry-run", stdout=StringIO())


@pytest.mark.django_db
def test_migrations_apply_cleanly():
    out = StringIO()
    call_command("showmigrations", "--plan", stdout=out)
    assert "[ ]" not in out.getvalue()


# 레거시 기준선의 알려진 결함. 고쳐지면 strict xfail 이 XPASS 로 실패하므로 여기서 지운다.
KNOWN_BROKEN_TEMPLATES = {
    # 어디서도 쓰지 않는 템플릿인데, 정의되지 않은 필터 has_protocol_parent 를 쓴다.
    "tags/sidebar_menu.html",
}


def _template_params():
    names = sorted(str(p.relative_to(TEMPLATE_DIR)).replace("\\", "/") for p in TEMPLATE_DIR.rglob("*.html"))
    return [
        pytest.param(n, marks=pytest.mark.xfail(strict=True, reason="레거시 기준선: 미사용·깨진 템플릿"))
        if n in KNOWN_BROKEN_TEMPLATES else n
        for n in names
    ]


@pytest.mark.parametrize("name", _template_params())
def test_template_compiles(name):
    from django.template.loader import get_template

    get_template(name)
