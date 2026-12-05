from datetime import date
from decimal import Decimal

SUPPORTED = {"ACT/ACT-ISDA", "ACT/365F", "ACT/360", "30/360-US", "30E/360"}

def year_fraction(start: date, end: date, convention: str) -> Decimal:
    """Return a signed year fraction between two dates."""
    if convention not in SUPPORTED:
        raise ValueError(f"Unsupported day-count convention: {convention}")
    if start == end:
        return Decimal("0")
    if end < start:
        return -year_fraction(end, start, convention)

    if convention == "ACT/365F":
        return Decimal((end - start).days) / Decimal(365)
    if convention == "ACT/360":
        return Decimal((end - start).days) / Decimal(360)
    if convention == "ACT/ACT-ISDA":
        total = Decimal("0")
        cursor = start
        while cursor < end:
            year_end = date(cursor.year + 1, 1, 1)
            segment_end = min(end, year_end)
            denominator = 366 if _is_leap(cursor.year) else 365
            total += Decimal((segment_end - cursor).days) / Decimal(denominator)
            cursor = segment_end
        return total
    if convention == "30E/360":
        d1 = min(start.day, 30)
        d2 = min(end.day, 30)
        days = 360 * (end.year - start.year) + 30 * (end.month - start.month) + d2 - d1
        return Decimal(days) / Decimal(360)

    # 30/360 US (NASD-style day adjustment; February special cases are intentionally
    # not modeled as a separate legal convention in this MVP).
    d1 = start.day
    d2 = end.day
    if d1 == 31:
        d1 = 30
    if d2 == 31 and d1 == 30:
        d2 = 30
    days = 360 * (end.year - start.year) + 30 * (end.month - start.month) + d2 - d1
    return Decimal(days) / Decimal(360)

def _is_leap(year: int) -> bool:
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
