from decimal import Decimal

def demand_at_price(reference_quantity: Decimal, reference_price: Decimal,
                    market_price: Decimal, elasticity: Decimal) -> Decimal:
    """
    Illustrative constant-elasticity demand curve:
    Q = Q0 * (P/P0)^epsilon. Usually epsilon is negative.
    This is a scenario model, not an empirical market-impact model.
    """
    if reference_quantity < 0 or reference_price <= 0 or market_price <= 0:
        raise ValueError("quantities cannot be negative and prices must be positive")
    ratio = market_price / reference_price
    return reference_quantity * (ratio ** elasticity)
