"""EXPLORATORY checks added after the extension results were seen. Not in docs/EXTENSION_SPEC.md.

X1: copper's gross exposure to US equities rose. Is that a few extreme days, was it already
    there before ChatGPT, and do other metals show it?
X2: the weekly delayed response of copper minus four metals is the only F3 test below 5%.
    Does it survive other week endings, dropping nickel, and false break dates?
X3: is the 2025-26 jump in rolling copper-equity correlation just April 2025?
X4: the planned lead check left out the S&P 500's own lead. What happens with it?
X5: how much does the single week ending 15 July 2022 matter for the weekly changes?
X6: are the 2018-26 Johansen results sensitive to critical values and lag length?
X4 to X6 were raised by the independent methods review.
"""
import numpy as np
import pandas as pd

from copper_ai import ext_data as d
from copper_ai import ext_stats as s
from copper_ai.ext_horizons import LAGS, NO_EQUITY, estimate, lagged
from copper_ai.ext_longrun import _trace, weekly_levels
from copper_ai.model import PLACEBO_DATES
from copper_ai.paths import POST_DATE, TABLES

FACTORS = {"SPX": "spx_ret", "NDX": "ndx_ret", "SOX": "semi_ret"}
SHOCK = ("2025-04-01", "2025-04-30")  # the US tariff sell-off and rebound


def gross_checks(p: pd.DataFrame) -> pd.DataFrame:
    """Change in exposure to one index, controlling for CSI 300, dollar and yield but no other US index."""
    pre = p[p.index < pd.Timestamp(POST_DATE)]
    n_drop = int(np.ceil(0.01 * len(p)))
    rows = []
    for name, col in FACTORS.items():
        size = p[col].abs()
        samples = {
            "full sample": (p, None),
            "without April 2025": (p[(p.index < SHOCK[0]) | (p.index > SHOCK[1])], None),
            "largest 1% of index moves dropped": (p.drop(index=size.nlargest(n_drop).index), None),
            **{f"placebo {c}": (pre, d.post(pre, c)) for c in PLACEBO_DATES},
        }
        for dep in ("cu", "cu - basket4", "zn", "basket4"):
            for label, (q, post) in samples.items():
                X = s.design(q, [col], controls=NO_EQUITY, post=post)
                rows.append(estimate(q[dep], X, {f"{col}_x_post": 1.0}, "daily", check=label, factor=name, dependent=dep))
    return pd.DataFrame(rows).assign(status="exploratory")


def lag_checks(weekly: pd.DataFrame, wednesday: pd.DataFrame, J: int = 4) -> pd.DataFrame:
    def row(p, y, label, post=None):
        q, semi, spx = lagged(p.assign(y=y, **({} if post is None else {"post": post})), J)
        X = s.design(q, semi + spx)
        return estimate(q["y"], X, {f"{c}_x_post": 1.0 for c in semi}, "weekly", check=label)

    key = "cu - basket4"
    pre = weekly[weekly.index < pd.Timestamp(POST_DATE)]
    no_ni = weekly["cu_ret"] - weekly[["al_ret", "pb_ret", "sn_ret"]].mean(axis=1)
    rows = [row(weekly, weekly[key], "as planned"), row(wednesday, wednesday[key], "weeks end Wednesday"),
            row(weekly, no_ni, "nickel left out"), row(weekly, weekly["cu - al"], "copper minus aluminium"),
            *[row(pre, pre[key], f"placebo {c}", d.post(pre, c)) for c in PLACEBO_DATES]]
    return pd.DataFrame(rows).assign(status="exploratory")


def april_correlation(p: pd.DataFrame, window: int = 252) -> pd.DataFrame:
    """Mean rolling copper-S&P 500 correlation, windows ending June 2025 to March 2026, with and without April 2025."""
    kept = p[(p.index < SHOCK[0]) | (p.index > SHOCK[1])]
    rows = [{"check": k, "mean_correlation": q["cu_ret"].rolling(window).corr(q["spx_ret"]).loc["2025-06":"2026-03"].mean()}
            for k, q in (("with", p), ("without", kept))]
    return pd.DataFrame(rows).assign(status="exploratory")


def lead_checks(panels: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Next-session semiconductor slope with the S&P 500 lead included as well."""
    rows = []
    for f, J in LAGS.items():
        q, semi, spx = lagged(panels[f], J, lead=True)
        q["spx_lead1"] = panels[f]["spx_ret"].shift(-1).reindex(q.index)
        for dep in ("cu", "cu - basket4", "zn"):
            X = s.design(q, ["semi_lead1", "spx_lead1", *semi, *spx])
            for name, w in {"change": {"semi_lead1_x_post": 1.0}, "pre slope": {"semi_lead1": 1.0},
                            "post slope": {"semi_lead1": 1.0, "semi_lead1_x_post": 1.0}}.items():
                rows.append(estimate(q[dep], X, w, f, quantity=name, dependent=dep))
    return pd.DataFrame(rows).assign(status="exploratory")


def one_week(weekly: pd.DataFrame, week: str = "2022-07-15") -> pd.DataFrame:
    kept = weekly.drop(index=pd.Timestamp(week))
    rows = [estimate(p[dep], s.design(p, ["semi_ret"]), {"semi_ret_x_post": 1.0}, "weekly", check=label, dependent=dep)
            for dep in ("cu", "cu - basket4", "zn") for label, p in (("all weeks", weekly), (f"without {week}", kept))]
    return pd.DataFrame(rows).assign(status="exploratory")


def johansen_checks(levels: pd.DataFrame, draws: int = 1999, block: int = 13, seed: int = s.SEED) -> pd.DataFrame:
    """Trace statistic at 0 and 1 lags, with a p-value from unlinked series built from 13-week blocks of own changes."""
    rng = np.random.default_rng(seed)
    rows = []
    for metal in ("cu", "cu_lme"):
        for index in ("semi", "comp"):
            y = levels[[metal, index]].dropna().to_numpy()
            diff = np.diff(y, axis=0)
            T = len(diff)
            for lags in (0, 1):
                actual = _trace(y, lags)[0]
                sims = np.empty(draws)
                for i in range(draws):
                    # Pairs stay together: shocks may be correlated, but nothing pulls the levels back.
                    at = (rng.integers(0, T - block + 1, -(-T // block))[:, None] + np.arange(block)).ravel()[:T]
                    sims[i] = _trace(np.vstack([y[:1], y[0] + np.cumsum(diff[at], axis=0)]), lags)[0]
                rows.append({"metal": metal, "index": index, "lags": lags, "trace": actual, "crit_table": 15.49,
                             "crit_block": np.quantile(sims, 0.95), "p": (1 + (sims >= actual).sum()) / (draws + 1),
                             "n": len(y)})
    return pd.DataFrame(rows).assign(status="exploratory")


def run() -> dict[str, pd.DataFrame]:
    daily, weekly = d.panel("daily"), d.panel("weekly")
    out = {"ext_x1_gross": gross_checks(daily),
           "ext_x2_lags": lag_checks(weekly, d.panel("weekly", weekday=2)),
           "ext_x3_april": april_correlation(daily),
           "ext_x4_leads": lead_checks({"daily": daily, "weekly": weekly}),
           "ext_x5_one_week": one_week(weekly),
           "ext_x6_johansen": johansen_checks(weekly_levels())}
    for name, table in out.items():
        table.to_csv(TABLES / f"{name}.csv", index=False)
    return out
