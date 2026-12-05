import unittest
from datetime import date
from decimal import Decimal as D
from bondiq.models import Bond
from bondiq.daycount import year_fraction
from bondiq.schedule import generate_cashflows, period_units
from bondiq.engine import price, dirty_price, accrued_interest, yield_to_maturity, risk_measures, price_change_estimate
from bondiq.elasticity import demand_at_price

def bond(**overrides):
    values = dict(face_value=D("100"), coupon_rate=D("0.05"),
                  issue_date=date(2024,1,1), maturity_date=date(2026,1,1),
                  settlement_date=date(2024,1,1), frequency=2,
                  day_count="ACT/ACT-ISDA", currency="USD")
    values.update(overrides)
    return Bond(**values)

class DayCountTests(unittest.TestCase):
    def test_act_365_fixed(self):
        self.assertEqual(year_fraction(date(2024,1,1), date(2025,1,1), "ACT/365F"),
                         D(366) / D(365))
    def test_act_360(self):
        self.assertEqual(year_fraction(date(2024,1,1), date(2024,7,1), "ACT/360"),
                         D(182) / D(360))
    def test_act_act_isda_leap_year(self):
        self.assertEqual(year_fraction(date(2024,1,1), date(2025,1,1), "ACT/ACT-ISDA"), D(1))
    def test_30e_360(self):
        self.assertEqual(year_fraction(date(2024,1,30), date(2024,2,29), "30E/360"), D(29)/D(360))
    def test_negative_interval(self):
        self.assertEqual(year_fraction(date(2025,1,1), date(2024,1,1), "ACT/365F"),
                         -D(366)/D(365))

class PricingTests(unittest.TestCase):
    def test_par_bond_prices_at_par(self):
        b = bond()
        result = price(b, D("0.05"))
        self.assertAlmostEqual(float(result["dirty_price"]), 100.0, places=8)
        self.assertAlmostEqual(float(result["clean_price"]), 100.0, places=8)
    def test_price_falls_when_yield_rises(self):
        b = bond()
        self.assertGreater(dirty_price(b, D("0.04")), dirty_price(b, D("0.06")))
    def test_clean_dirty_identity(self):
        b = bond(settlement_date=date(2024,3,1))
        result = price(b, D("0.05"))
        self.assertAlmostEqual(float(result["dirty_price"] - result["clean_price"]),
                               float(result["accrued_interest"]), places=12)
    def test_accrued_zero_on_coupon_date(self):
        b = bond(settlement_date=date(2024,7,1))
        self.assertEqual(accrued_interest(b), D("0"))
    def test_ytm_round_trip(self):
        b = bond(settlement_date=date(2024,3,1))
        clean = price(b, D("0.047"))["clean_price"]
        solved = yield_to_maturity(b, clean)
        self.assertAlmostEqual(float(solved), 0.047, places=9)
    def test_zero_coupon(self):
        b = bond(coupon_rate=D("0"))
        self.assertEqual(accrued_interest(b), D("0"))
        self.assertLess(dirty_price(b, D("0.05")), D("100"))
    def test_cashflow_principal_only_at_maturity(self):
        flows = generate_cashflows(bond())
        self.assertEqual(sum(1 for f in flows if f.principal > 0), 1)
        self.assertEqual(flows[-1].principal, D("100"))
    def test_short_first_stub_is_prorated(self):
        b = bond(issue_date=date(2024,1,15), maturity_date=date(2026,1,1),
                 settlement_date=date(2024,1,15))
        flows = generate_cashflows(b)
        self.assertLess(period_units(b, flows[0].accrual_start, flows[0].accrual_end), D("1"))
        self.assertLess(flows[0].coupon, D("2.5"))
    def test_duration_positive(self):
        risk = risk_measures(bond(), D("0.05"))
        self.assertGreater(risk["macaulay_duration"], D("0"))
        self.assertGreater(risk["modified_duration"], D("0"))
        self.assertGreater(risk["convexity"], D("0"))
    def test_price_shock_returns_exact_repricing(self):
        b = bond()
        result = price_change_estimate(b, D("0.05"), D("0.01"))
        self.assertLess(result["exact_shocked_price"], dirty_price(b, D("0.05")))
    def test_invalid_yield(self):
        with self.assertRaises(ValueError):
            dirty_price(bond(), D("-2"))
    def test_invalid_bond_dates(self):
        with self.assertRaises(ValueError):
            bond(settlement_date=date(2026,1,1))

class ElasticityTests(unittest.TestCase):
    def test_negative_elasticity_reduces_demand_when_price_rises(self):
        q = demand_at_price(D("1000"), D("100"), D("110"), D("-1.2"))
        self.assertLess(q, D("1000"))
    def test_invalid_price(self):
        with self.assertRaises(ValueError):
            demand_at_price(D("100"), D("0"), D("10"), D("-1"))

if __name__ == "__main__":
    unittest.main()
