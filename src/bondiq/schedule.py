import calendar
from functools import lru_cache
from datetime import date
from dataclasses import dataclass
from decimal import Decimal
from .daycount import year_fraction
from .models import Bond

@dataclass(frozen=True)
class CashFlow:
    payment_date: date
    coupon: Decimal
    principal: Decimal
    total: Decimal
    accrual_start: date
    accrual_end: date

def add_months(value: date, months: int) -> date:
    """Calendar month arithmetic with end-of-month preservation."""
    month_index = value.year * 12 + value.month - 1 + months
    year, month0 = divmod(month_index, 12)
    month = month0 + 1
    last = calendar.monthrange(year, month)[1]
    was_eom = value.day == calendar.monthrange(value.year, value.month)[1]
    day = last if was_eom else min(value.day, last)
    return date(year, month, day)

@lru_cache(maxsize=4096)
def period_units(bond: Bond, start: date, end: date) -> Decimal:
    """Length of a coupon period measured in regular coupon-period units.

    Regular periods equal one. Initial short/long stubs are measured against the
    nominal regular period ending on the same coupon date.
    """
    regular_start = add_months(end, -(12 // bond.frequency))
    reference = year_fraction(regular_start, end, bond.day_count)
    if reference == 0:
        raise ValueError("Reference coupon period has zero day-count fraction")
    return year_fraction(start, end, bond.day_count) / reference


def coupon_periods(bond: Bond):
    months = 12 // bond.frequency
    dates = [bond.maturity_date]
    cursor = bond.maturity_date
    while True:
        previous = add_months(cursor, -months)
        if previous <= bond.issue_date:
            dates.append(bond.issue_date)
            break
        dates.append(previous)
        cursor = previous
        if len(dates) > 1200:
            raise ValueError("Schedule exceeds 1,200 periods")
    dates.reverse()
    return list(zip(dates[:-1], dates[1:]))

@lru_cache(maxsize=4096)
def generate_cashflows(bond: Bond):
    flows = []
    for start, end in coupon_periods(bond):
        # Regular coupons use the contractual frequency. A short/long first stub
        # is prorated using the selected day-count convention.
        units = period_units(bond, start, end)
        coupon = (bond.face_value * bond.coupon_rate
                  / Decimal(bond.frequency) * units)
        principal = bond.face_value if end == bond.maturity_date else Decimal("0")
        flows.append(CashFlow(end, coupon, principal, coupon + principal, start, end))
    return flows
