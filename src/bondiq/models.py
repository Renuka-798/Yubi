from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from .daycount import SUPPORTED

@dataclass(frozen=True)
class Bond:
    face_value: Decimal
    coupon_rate: Decimal          # annual rate, e.g. Decimal("0.05")
    issue_date: date
    maturity_date: date
    settlement_date: date
    frequency: int = 2            # payments per year: 1, 2, 4, 12
    day_count: str = "ACT/ACT-ISDA"
    currency: str = "USD"

    def __post_init__(self):
        if self.face_value <= 0:
            raise ValueError("face_value must be positive")
        if self.coupon_rate < 0:
            raise ValueError("coupon_rate cannot be negative")
        if self.frequency not in (1, 2, 4, 12):
            raise ValueError("frequency must be one of 1, 2, 4, 12")
        if self.issue_date >= self.maturity_date:
            raise ValueError("issue_date must be before maturity_date")
        if not (self.issue_date <= self.settlement_date < self.maturity_date):
            raise ValueError("settlement_date must be on/after issue and before maturity")
        if self.day_count not in SUPPORTED:
            raise ValueError(f"Unsupported day_count: {self.day_count}")
        if not self.currency or len(self.currency) != 3:
            raise ValueError("currency must be a three-letter code")
