"""Тесты праздничного отключения приёма кодов (Telegram)."""
from datetime import datetime

import pytest
from freezegun import freeze_time

import src.utils.blackout as blackout
import src.utils.code_acceptance_schedule as schedule
from src.utils.blackout import (
    DEFAULT_BLACKOUT_MESSAGE,
    MOSCOW_TZ,
    get_blackout_message,
    is_blackout_active,
)
from src.utils.code_acceptance_schedule import is_session_allowed_to_proceed

NY = {"start": "2026-12-31T00:00:00", "end": "2027-01-03T00:00:00", "message": "🎄 ТЕКСТ"}


def _msk(*args):
    return MOSCOW_TZ.localize(datetime(*args))


def _periods(monkeypatch, periods):
    monkeypatch.setattr(
        blackout.ConfigLoader, "get_config", lambda: {"blackout_periods": periods}
    )


@pytest.mark.parametrize("now, expected", [
    (_msk(2026, 12, 30, 23, 59, 59), False),
    (_msk(2026, 12, 31, 0, 0, 0), True),
    (_msk(2027, 1, 2, 23, 59, 59), True),
    (_msk(2027, 1, 3, 0, 0, 0), False),
])
def test_boundaries(monkeypatch, now, expected):
    _periods(monkeypatch, [NY])
    assert is_blackout_active(now) is expected


def test_message_custom_and_default(monkeypatch):
    _periods(monkeypatch, [NY])
    assert get_blackout_message(_msk(2027, 1, 1)) == "🎄 ТЕКСТ"
    _periods(monkeypatch, [{"start": NY["start"], "end": NY["end"]}])
    assert get_blackout_message(_msk(2027, 1, 1)) == DEFAULT_BLACKOUT_MESSAGE
    assert get_blackout_message(_msk(2027, 1, 3)) is None


def test_invalid_period_skipped(monkeypatch):
    _periods(monkeypatch, [{"start": "bad", "end": "worse"}, NY])
    assert is_blackout_active(_msk(2027, 1, 1)) is True


def test_schedule_blocked_by_blackout(monkeypatch):
    monkeypatch.setattr(schedule, "is_blackout_active", lambda now=None: True)
    assert is_session_allowed_to_proceed() is False


def test_schedule_works_without_blackout(monkeypatch):
    monkeypatch.setattr(schedule, "is_blackout_active", lambda now=None: False)
    monkeypatch.setattr(
        schedule.ConfigLoader, "get_config", lambda: {"working_hours": {"monday": 16}}
    )
    # 09:00 UTC == 12:00 MSK, понедельник 28.12.2026, до закрытия в 16:00.
    # Без tz_offset: pytz сам конвертирует UTC→MSK, двойного сдвига нет.
    with freeze_time("2026-12-28 09:00:00"):
        assert is_session_allowed_to_proceed() is True

def test_schedule_closed_after_limit(monkeypatch):
    monkeypatch.setattr(schedule, "is_blackout_active", lambda now=None: False)
    monkeypatch.setattr(
        schedule.ConfigLoader, "get_config", lambda: {"working_hours": {"monday": 16}}
    )
    with freeze_time("2026-12-28 13:00:00"):  # 16:00 MSK — ровно закрытие
        assert is_session_allowed_to_proceed() is False