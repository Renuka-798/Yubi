from decimal import Decimal, localcontext
from .daycount import year_fraction
from .models import Bond
from .schedule import generate_cashflows, coupon_periods, period_units

ZERO = Decimal("0")

def _discount_factor(yield_rate: Decimal, frequency: int, t: Decimal) -> Decimal:
    base = Decimal("1") + yield_rate / Decimal(frequency)
    if base <= 0:
        raise ValueError("yield must be greater than -frequency")
    exponent = Decimal(frequency) * t
    return base ** exponent


def _coupon_period_time(bond: Bond, payment_date) -> Decimal:
    """Time to payment in coupon periods, anchored to the actual coupon schedule.

    This avoids treating unequal calendar half-years (especially around leap years)
    as identical ACT/ACT-ISDA year fractions for nominal coupon compounding.
    """
    periods = coupon_periods(bond)
    settlement_index = None
    for i, (start, end) in enumerate(periods):
        if start <= bond.settlement_date < end:
            settlement_index = i
            break
    if settlement_index is None:
        raise ValueError("Settlement date is not inside a coupon accrual period")
    payment_index = next((i for i, (_, end) in enumerate(periods) if end == payment_date), None)
    if payment_index is None or payment_index < settlement_index:
        raise ValueError("Payment date is not a future coupon date")
    start, end = periods[settlement_index]
    full = year_fraction(start, end, bond.day_count)
    elapsed = year_fraction(start, bond.settlement_date, bond.day_count)
    remaining = period_units(bond, start, end) * (Decimal("1") - elapsed / full)
    later_units = sum((period_units(bond, periods[i][0], periods[i][1])
                       for i in range(settlement_index + 1, payment_index + 1)), Decimal("0"))
    return remaining + later_units

def accrued_interest(bond: Bond) -> Decimal:
    for flow in generate_cashflows(bond):
        if flow.accrual_start <= bond.settlement_date < flow.accrual_end:
            full = year_fraction(flow.accrual_start, flow.accrual_end, bond.day_count)
            elapsed = year_fraction(flow.accrual_start, bond.settlement_date, bond.day_count)
            if full == 0:
                return ZERO
            return flow.coupon * elapsed / full
    return ZERO

def dirty_price(bond: Bond, yield_rate: Decimal) -> Decimal:
    """Present value of future cash flows per bond, including accrued interest."""
    if yield_rate <= Decimal(-bond.frequency):
        raise ValueError("yield must be greater than -frequency")
    total = ZERO
    for flow in generate_cashflows(bond):
        if flow.payment_date <= bond.settlement_date:
            continue
        t = _coupon_period_time(bond, flow.payment_date) / Decimal(bond.frequency)
        total += flow.total / _discount_factor(yield_rate, bond.frequency, t)
    return total

def price(bond: Bond, yield_rate: Decimal) -> dict:
    dirty = dirty_price(bond, yield_rate)
    accrued = accrued_interest(bond)
    return {
        "dirty_price": dirty,
        "accrued_interest": accrued,
        "clean_price": dirty - accrued,
        "currency": bond.currency,
    }

def yield_to_maturity(bond: Bond, target_clean_price: Decimal,
                      tolerance: Decimal = Decimal("1e-12"),
                      max_iterations: int = 300) -> Decimal:
    """Solve YTM with bisection; target is clean price."""
    target_dirty = target_clean_price + accrued_interest(bond)
    low = Decimal(-bond.frequency) + Decimal("1e-10")
    high = Decimal("1")
    # Expand the upper bracket until price(high) <= target.
    while dirty_price(bond, high) > target_dirty and high < Decimal("100000"):
        high *= 2
    if dirty_price(bond, low) < target_dirty:
        raise ValueError("Target price is outside the supported yield bracket")
    if dirty_price(bond, high) > target_dirty:
        raise ValueError("Could not bracket yield root")
    for _ in range(max_iterations):
        mid = (low + high) / 2
        value = dirty_price(bond, mid)
        if abs(value - target_dirty) <= tolerance:
            return mid
        if value > target_dirty:
            low = mid
        else:
            high = mid
    if abs(dirty_price(bond, (low + high) / 2) - target_dirty) > tolerance * 10:
        raise ArithmeticError("YTM solver did not converge")
    return (low + high) / 2

def risk_measures(bond: Bond, yield_rate: Decimal) -> dict:
    """Return Macaulay duration (years), modified duration, and convexity."""
    p = dirty_price(bond, yield_rate)
    if p <= 0:
        raise ValueError("Bond price must be positive for risk measures")
    base = Decimal("1") + yield_rate / Decimal(bond.frequency)
    pv_weighted_time = ZERO
    convexity_sum = ZERO
    for flow in generate_cashflows(bond):
        if flow.payment_date <= bond.settlement_date:
            continue
        t = _coupon_period_time(bond, flow.payment_date) / Decimal(bond.frequency)
        pv = flow.total / _discount_factor(yield_rate, bond.frequency, t)
        pv_weighted_time += t * pv
        convexity_sum += pv * t * (t + Decimal(1) / Decimal(bond.frequency))
    macaulay = pv_weighted_time / p
    modified = macaulay / base
    convexity = convexity_sum / (p * base * base)
    return {
        "macaulay_duration": macaulay,
        "modified_duration": modified,
        "convexity": convexity,
    }

def price_change_estimate(bond: Bond, yield_rate: Decimal, delta_yield: Decimal) -> dict:
    """First/second-order duration-convexity estimate and exact repricing."""
    current = dirty_price(bond, yield_rate)
    risk = risk_measures(bond, yield_rate)
    dy = delta_yield
    estimated_return = (-risk["modified_duration"] * dy
                        + Decimal("0.5") * risk["convexity"] * dy * dy)
    shocked = dirty_price(bond, yield_rate + dy)
    return {
        "estimated_price": current * (Decimal("1") + estimated_return),
        "exact_shocked_price": shocked,
        "estimated_return": estimated_return,
        "exact_return": shocked / current - Decimal("1"),
    }
