"""Wagtail 버전 차이를 하네스 안에서만 흡수한다.

하네스는 업그레이드 '전과 후' 모두에서 같은 테스트로 돌아야 한다.
Wagtail 3.0 에서 `wagtail.core` 가 `wagtail` 로 옮겨졌고 5.0 에서 옛 경로가 제거됐으므로,
새 경로를 먼저 찾고 없으면 옛 경로를 쓴다. (notes/gap.md A11)
"""
try:  # Wagtail 3.0+
    from wagtail.models import Page, get_page_models  # noqa: F401
except ImportError:  # Wagtail 2.x
    from wagtail.core.models import Page, get_page_models  # noqa: F401
