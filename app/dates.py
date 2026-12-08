from datetime import date, datetime, timedelta


def resolve_relative_date(text: str, now: datetime) -> date:
    if text == "내일":
        return now.date() + timedelta(days=1)

    if text in {"금요일", "금요일까지"}:
        days_until_friday = (4 - now.weekday()) % 7
        return now.date() + timedelta(days=days_until_friday)

    raise ValueError(f"지원하지 않는 날짜 표현: {text}")
