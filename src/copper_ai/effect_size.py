"""Back-of-envelope price effect of AI capex on copper.

dP/P ~= (dD_AI / Q) / (eps_s + eps_d)
"""
from pathlib import Path

import pandas as pd

from copper_ai.paths import TABLES

BASELINE = {"cost_per_mw_usd": 40e6, "copper_t_per_mw": 35.0, "elasticity_sum": 0.5}

# Illustrative assumptions chosen to show how the answer moves. They are not estimates
# and have no source. Each pair is (value giving a smaller effect, value giving a larger one).
ILLUSTRATIVE_RANGES = {
    "cost_per_mw_usd": (60e6, 20e6),
    "copper_t_per_mw": (25.0, 50.0),
    "elasticity_sum": (1.0, 0.25),
}

CASE_NAMES = {
    "cost_per_mw_usd": ("Higher cost per MW", "Lower cost per MW"),
    "copper_t_per_mw": ("Lower copper intensity", "Higher copper intensity"),
    "elasticity_sum": ("Higher total elasticity", "Lower total elasticity"),
}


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


def sensitivity_table(capex_usd: float = 10e9, annual_demand_t: float = 28e6) -> pd.DataFrame:
    """Baseline, each factor varied alone, then all three together in each direction."""
    cases = [("Baseline", {})]
    for factor, values in ILLUSTRATIVE_RANGES.items():
        cases += [(n, {factor: v}) for n, v in zip(CASE_NAMES[factor], values)]
    cases += [
        ("Joint low effect", {f: v[0] for f, v in ILLUSTRATIVE_RANGES.items()}),
        ("Joint high effect", {f: v[1] for f, v in ILLUSTRATIVE_RANGES.items()}),
    ]

    rows = []
    for case, changes in cases:
        p = BASELINE | changes
        rows.append(
            {
                "case": case,
                "basis": "illustrative assumption" if changes else "project baseline",
                "capex_usd_bn": capex_usd / 1e9,
                "annual_demand_mt": annual_demand_t / 1e6,
                "cost_per_mw_usd_m": p["cost_per_mw_usd"] / 1e6,
                "copper_t_per_mw": p["copper_t_per_mw"],
                "elasticity_sum": p["elasticity_sum"],
                "extra_copper_t": capex_usd / p["cost_per_mw_usd"] * p["copper_t_per_mw"],
                "price_effect_pct": 100
                * price_effect(capex_usd, annual_demand_t=annual_demand_t, **p),
            }
        )
    return pd.DataFrame(rows)


def write_effect_size_table(out_dir: Path | str = TABLES) -> Path:
    """Write effect_size.csv and return its path."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "effect_size.csv"
    sensitivity_table().round({"extra_copper_t": 1, "price_effect_pct": 5}).to_csv(
        path, index=False
    )
    return path
