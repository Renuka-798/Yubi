import json
from datetime import date
from decimal import Decimal
from pathlib import Path
from .models import Bond
from .engine import price, yield_to_maturity, risk_measures, price_change_estimate
from .schedule import generate_cashflows

def D(value):
    return Decimal(str(value))

def load_bond(raw):
    return Bond(
        face_value=D(raw["face_value"]),
        coupon_rate=D(raw["coupon_rate"]),
        issue_date=date.fromisoformat(raw["issue_date"]),
        maturity_date=date.fromisoformat(raw["maturity_date"]),
        settlement_date=date.fromisoformat(raw["settlement_date"]),
        frequency=int(raw.get("frequency", 2)),
        day_count=raw.get("day_count", "ACT/ACT-ISDA"),
        currency=raw.get("currency", "USD"),
    )

def run_sample(data_path=None):
    path = Path(data_path) if data_path else Path("data/sample_bonds.json")
    records = json.loads(path.read_text(encoding="utf-8"))
    results = []
    for raw in records:
        bond = load_bond(raw["bond"])
        y = D(raw["yield_rate"])
        valuation = price(bond, y)
        risk = risk_measures(bond, y)
        flows = generate_cashflows(bond)
        results.append({
            "bond_id": raw["bond_id"],
            "clean_price": str(valuation["clean_price"]),
            "dirty_price": str(valuation["dirty_price"]),
            "accrued_interest": str(valuation["accrued_interest"]),
            "yield_rate": str(y),
            "macaulay_duration": str(risk["macaulay_duration"]),
            "modified_duration": str(risk["modified_duration"]),
            "convexity": str(risk["convexity"]),
            "cashflow_count": len(flows),
        })
    print(json.dumps({"engine": "BondIQ", "bonds_processed": len(results),
                      "results": results}, indent=2))
    return results

if __name__ == "__main__":
    run_sample()
