# market_calendar.py
"""Is the US stock market (NYSE/Nasdaq) open today?

The brief is only sent on trading days: no weekends, no market holidays.
Holidays are computed from the NYSE rules, so there is no list to update each
year. Half-days (e.g. the Friday after Thanksgiving) count as open.

Unscheduled closures (national days of mourning, weather) can't be predicted
and are not covered.

CLI (used by the GitHub workflow):  python3 market_calendar.py
prints `closed=true|false` and `reason=...` for $GITHUB_OUTPUT.
"""

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")


def _nth_weekday(year, month, weekday, n):
    """n-th given weekday (Mon=0) of a month."""
    first = date(year, month, 1)
    return first + timedelta(days=(weekday - first.weekday()) % 7 + 7 * (n - 1))


def _last_weekday(year, month, weekday):
    nxt = date(year + (month == 12), month % 12 + 1, 1)
    last = nxt - timedelta(days=1)
    return last - timedelta(days=(last.weekday() - weekday) % 7)


def _easter(year):
    """Gregorian Easter Sunday (anonymous algorithm)."""
    a, b, c = year % 19, year // 100, year % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = (h + l - 7 * m + 114) % 31 + 1
    return date(year, month, day)


def _observed(d, saturday_moves_to_friday=True):
    """Fixed-date holidays: Sunday -> Monday, Saturday -> Friday before."""
    if d.weekday() == 6:
        return d + timedelta(days=1)
    if d.weekday() == 5:
        return d - timedelta(days=1) if saturday_moves_to_friday else None
    return d


def market_holidays(year):
    """{date: name} of full-day NYSE closures in a year."""
    holidays = {
        # New Year's Day on a Saturday is NOT observed the Friday before.
        _observed(date(year, 1, 1), saturday_moves_to_friday=False): "New Year's Day",
        _nth_weekday(year, 1, 0, 3): "Martin Luther King Jr. Day",
        _nth_weekday(year, 2, 0, 3): "Presidents' Day",
        _easter(year) - timedelta(days=2): "Good Friday",
        _last_weekday(year, 5, 0): "Memorial Day",
        _observed(date(year, 7, 4)): "Independence Day",
        _nth_weekday(year, 9, 0, 1): "Labor Day",
        _nth_weekday(year, 11, 3, 4): "Thanksgiving",
        _observed(date(year, 12, 25)): "Christmas",
    }
    if year >= 2022:
        holidays[_observed(date(year, 6, 19))] = "Juneteenth"
    holidays.pop(None, None)
    return holidays


def market_closed_reason(day=None):
    """Why the market is closed on `day` (default: today in New York), or None."""
    day = day or datetime.now(NY).date()
    if day.weekday() >= 5:
        return "weekend"
    return market_holidays(day.year).get(day)


if __name__ == "__main__":
    reason = market_closed_reason()
    print(f"closed={'true' if reason else 'false'}")
    print(f"reason={reason or ''}")
