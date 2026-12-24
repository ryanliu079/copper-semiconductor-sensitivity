"""Matched daily prices for London and Shanghai. See docs/LME_TIMING_SPEC.md."""

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import norm

from copper_ai.ext_download import parse_lme
from copper_ai.futures import select_contracts, same_contract_returns
from copper_ai.panel import load_contracts
from copper_ai.paths import DATA_RAW, POST_DATE
from copper_ai.transmission_data import NY, us, clock_panel, copper

METALS = ["shfe", "lme", "cash"]
DAY = pd.Timedelta(days=1)


def london_returns(levels, dates):
    if not levels.index.is_unique:
        raise ValueError("Duplicate London date")
    today = levels.reindex(dates)
    yesterday = levels.reindex(dates - DAY).set_axis(dates)
    if ((today <= 0) | (yesterday <= 0)).any().any():
        raise ValueError("Non-positive LME price")
    return np.log(today / yesterday)


def build():
    contracts = load_contracts()
    cu = contracts[contracts.contract.str.startswith("cu")]
    leader = select_contracts(cu)
    _, sessions = copper()
    panel = clock_panel(sessions).drop(columns="cu")
    panel["shfe"] = same_contract_returns(cu, leader).reindex(panel.index)
    files = DATA_RAW / "extension" / "2026-12-24"
    levels = pd.concat(
        [
            parse_lme(
                (files / f"westmetall_cu_{y}_2026-12-24.html").read_text(
                    encoding="utf-8", errors="replace"
                )
            )
            for y in range(2018, 2026)
        ]
    )
    rets = london_returns(levels[["three_month", "cash"]], panel.index)
    panel = panel.join(rets.rename(columns={"three_month": "lme"})).dropna()
    cutoff = (panel.index + pd.Timedelta("13:25:00")).tz_localize("Europe/London")
    start = (panel.index + pd.Timedelta("09:35:00")).tz_localize(NY)
    if not (cutoff < start).all():
        raise ValueError("London window overlaps US response")
    for sym, key in [("SMH", "semi"), ("SPY", "spy")]:
        quotes = us(sym)
        d = panel.index - 2 * DAY
        panel[key + "_early"] = np.log(
            quotes.reindex(d + pd.Timedelta("16:00:00")).values
            / quotes.reindex(d + pd.Timedelta("13:05:00")).values
        )
    return panel


def fit(data, source, target, controls):
    x = sm.add_constant(data[[source, *controls]])
    design = x.join(
        x.mul((data.index >= POST_DATE).astype(float), axis=0).add_suffix("_post")
    )
    fit = sm.OLS(data[target], design).fit()
    influence = (
        fit.model.pinv_wexog[[1, x.shape[1] + 1]].T * fit.resid.to_numpy()[:, None]
    )
    return fit.params.iloc[[1, x.shape[1] + 1]].to_numpy(), influence


def summarize(coef, scores):
    n = len(scores)
    lags = int(4 * (n / 100) ** (2 / 9))
    out = {"n": n, "lags": lags}
    for name, weights in [("pre", [1, 0]), ("post", [1, 1]), ("change", [0, 1])]:
        u = scores @ weights
        var = u @ u + sum(
            2 * (1 - j / (lags + 1)) * (u[j:] @ u[:-j]) for j in range(1, lags + 1)
        )
        se = np.sqrt(var)
        b = coef @ weights
        out.update(
            {
                name: b,
                name + "_lo": b - 1.95996398454 * se,
                name + "_hi": b + 1.95996398454 * se,
                name + "_p": 2 * norm.sf(abs(b / se)),
            }
        )
    return out


def compare(panel):
    rows = []
    for window in [
        "remaining",
        "add_gap",
        "add_remaining",
        "add_full",
        "late",
        "early",
    ]:
        data = panel.dropna() if window == "early" else panel
        fits = {}
        for m in METALS:
            if window in ("late", "early"):
                fits[m] = fit(data, "semi_" + window, m, ["spy_" + window])
            else:
                controls = ["semi_late", "spy_late", "spy_remaining"]
                if window.startswith("add_"):
                    controls.append("spy_gap")
                fits[m] = fit(data, m, "semi_" + window.removeprefix("add_"), controls)
        fits["lme_minus_shfe"] = tuple(a - b for a, b in zip(fits["lme"], fits["shfe"]))
        for m, (b, u) in fits.items():
            rows.append(
                dict(
                    window=window,
                    metal=m,
                    start=data.index.min().date(),
                    end=data.index.max().date(),
                    pre_days=(data.index < POST_DATE).sum(),
                    **summarize(b, u),
                )
            )
    # Added after the separate results. Condition on the other venue as well.
    for m, other in [("lme", "shfe"), ("shfe", "lme")]:
        b, u = fit(
            panel,
            m,
            "semi_remaining",
            [other, "semi_late", "spy_late", "spy_remaining"],
        )
        rows.append(
            dict(
                window="joint_posthoc",
                metal=m,
                start=panel.index.min().date(),
                end=panel.index.max().date(),
                pre_days=(panel.index < POST_DATE).sum(),
                **summarize(b, u),
            )
        )
    return pd.DataFrame(rows)
