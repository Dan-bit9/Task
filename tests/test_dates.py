from datetime import date, datetime
from zoneinfo import ZoneInfo

from app.dates import resolve_relative_date


NOW = datetime(2026, 12, 8, 12, 0, tzinfo=ZoneInfo("Asia/Seoul"))


def test_resolve_relative_date_tomorrow_from_reference_datetime():
    assert resolve_relative_date("내일", NOW) == date(2026, 12, 9)


def test_resolve_relative_date_friday_and_by_friday_are_same_date():
    assert resolve_relative_date("금요일", NOW) == date(2026, 12, 11)
    assert resolve_relative_date("금요일까지", NOW) == date(2026, 12, 11)
