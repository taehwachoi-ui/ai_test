"""하네스 공통 픽스처.

- 테스트 DB 에 저장소의 샘플 데이터(load_initial_data)를 세션당 한 번 넣는다.
- 매장 '영업 중' 표시가 현재 시각에 따라 달라지므로 시각을 고정한다.
"""
import datetime as _dt

import pytest
from django.core.management import call_command

# 2022-04-13(수) 10:00 — 원본 스냅샷 시점 근처의 평일 오전으로 고정.
FROZEN_NOW = _dt.datetime(2022, 4, 13, 10, 0, 0)


class _FrozenDatetime(_dt.datetime):
    @classmethod
    def now(cls, tz=None):
        return FROZEN_NOW if tz is None else FROZEN_NOW.replace(tzinfo=tz)


@pytest.fixture(scope="session")
def django_db_setup(django_db_setup, django_db_blocker):
    with django_db_blocker.unblock():
        call_command("load_initial_data")


@pytest.fixture(autouse=True)
def _freeze_location_clock(monkeypatch):
    import bakerydemo.locations.models as location_models

    monkeypatch.setattr(location_models, "datetime", _FrozenDatetime)
