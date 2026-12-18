"""Back-of-envelope price effect of AI capex on copper.

dP/P ~= (dD_AI / Q) / (eps_s + eps_d)
"""
from itertools import product

import pandas as pd


def price_effect(
    capex_usd: float = 10e9,
    cost_per_mw_usd: float = 40e6,
    copper_t_per_mw: float = 35.0,
    annual_demand_t: float = 28e6,
    elasticity_sum: float = 0.5,
) -> float:
    """Fractional price change (0.0006 = 0.06%)."""
    mw = capex_usd / cost_per_mw_usd
    extra_demand_t = mw * copper_t_per_mw
    return (extra_demand_t / annual_demand_t) / elasticity_sum


def sensitivity_table(
    costs_per_mw_usd=(20e6, 40e6, 60e6),
    copper_t_per_mw=(25.0, 35.0, 50.0),
    elasticity_sums=(0.25, 0.5, 1.0),
    capex_usd: float = 10e9,
) -> pd.DataFrame:
    """Grid of price effects. Ranges are placeholders: agree them with Ryan."""
    rows = [
        {
            "cost_per_mw_usd_m": c / 1e6,
            "copper_t_per_mw": t,
            "elasticity_sum": e,
            "price_effect_pct": 100 * price_effect(capex_usd, c, t, elasticity_sum=e),
        }
        for c, t, e in product(costs_per_mw_usd, copper_t_per_mw, elasticity_sums)
    ]
    return pd.DataFrame(rows)
