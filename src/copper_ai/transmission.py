"""Directional local projections, with Newey-West applied to daily score sums."""

import numpy as np
import pandas as pd
from scipy.stats import norm
from statsmodels.stats.multitest import multipletests
from copper_ai.paths import POST_DATE

PRIMARY = ("0-5", "0-30", "front")
DIRECTIONS = (("cu", "semi"), ("semi", "cu"))


def project(frame, source, target, same=False):
    # Absorb separate time-of-day intercepts in each regime by demeaning.
    columns = [source, "spy"] + ([] if same else [target])
    if same:
        outcomes = pd.DataFrame({"same": frame[target]})
    else:
        a, b, c = [frame[target + str(h)] for h in (5, 15, 30)]
        outcomes = pd.DataFrame(
            {
                "0-5": a,
                "0-15": b,
                "0-30": c,
                "5-15": b - a,
                "15-30": c - b,
                "front": a - (c - a) / 5,
            }
        )
    z = frame[columns].join(outcomes)
    z -= z.groupby([frame.post, frame.index.hour * 60 + frame.index.minute]).transform(
        "mean"
    )
    daily = frame.index.normalize()
    days = daily.unique()
    lags = int(4 * (len(days) / 100) ** (2 / 9))
    slopes = []
    scores = []
    for regime in [0, 1]:
        rows = frame.post.eq(regime)
        x = z.loc[rows, columns].to_numpy()
        y = z.loc[rows, outcomes.columns].to_numpy()
        inv = np.linalg.inv(x.T @ x)
        beta = inv @ x.T @ y
        slopes.append(beta[0])
        influence = (x @ inv[:, 0, None]) * (y - x @ beta)
        scores.append(
            pd.DataFrame(influence, index=daily[rows])
            .groupby(level=0)
            .sum()
            .reindex(days, fill_value=0)
            .to_numpy()
        )
    out = pd.DataFrame(
        {
            "window": outcomes.columns,
            "source": source,
            "target": target,
            "rows": len(frame),
            "days": len(days),
            "lags": lags,
        }
    )
    for label, estimate, u in [
        ("pre", slopes[0], scores[0]),
        ("post", slopes[1], scores[1]),
        ("change", slopes[1] - slopes[0], scores[1] - scores[0]),
    ]:
        v = (u * u).sum(axis=0)
        for j in range(1, lags + 1):
            v += 2 * (1 - j / (lags + 1)) * (u[j:] * u[:-j]).sum(axis=0)
        se = np.sqrt(v)
        out[label] = estimate
        out[label + "_se"] = se
        out[label + "_lo"] = estimate - norm.ppf(0.975) * se
        out[label + "_hi"] = estimate + norm.ppf(0.975) * se
        out[label + "_p"] = 2 * norm.sf(abs(estimate / se))
    return out


def run(panels, sessions):
    base = panels["SMH"]
    pre = base[base.post == 0]
    variants = {
        "main": base,
        "SOXX": panels["SOXX"],
        "US date": base.assign(post=(base.index >= POST_DATE).astype(int)),
        "after open": base.between_time("10:05", "11:30"),
        "placebo": pre.assign(post=(pre.date >= "2021-01-01").astype(int)),
        "volume matched": base[
            base.date.isin(sessions.index[sessions.volume == sessions.bar_volume])
        ],
    }
    tables = []
    for source, target in DIRECTIONS:
        cap = base[source].abs().groupby(base.post).transform("quantile", q=0.99)
        variants["trim"] = base[base[source].abs() <= cap]
        for check, frame in variants.items():
            for same in [False, True]:
                tables.append(project(frame, source, target, same).assign(check=check))
    out = pd.concat(tables, ignore_index=True)
    primary = (out.check == "main") & out.window.isin(PRIMARY)
    out["status"] = np.select(
        [primary, out.check == "volume matched"],
        ["primary", "exploratory"],
        default="secondary",
    )
    out.loc[primary, "holm"] = multipletests(
        out.loc[primary, "change_p"], method="holm"
    )[1]
    return out


def clock_models(frame):
    import statsmodels.api as sm

    post = (frame.index >= POST_DATE).astype(float)
    rows = []
    for regime in ("matched", "additive", "reverse"):
        for window in (
            ["daytime"] if regime == "reverse" else ["gap", "remaining", "full"]
        ):
            if regime == "reverse":
                target = "cu"
                terms = ["semi_late", "spy_late"]
            else:
                target = "semi_" + window
                terms = ["cu", "semi_late", "spy_late"]
                terms += (
                    ["spy_" + window]
                    if regime == "matched"
                    else ["spy_gap", "spy_remaining"]
                )
            x = sm.add_constant(frame[terms])
            X = x.join(x.mul(post, axis=0).add_suffix("_post"))
            lags = int(4 * (len(frame) / 100) ** (2 / 9))
            model = sm.OLS(frame[target], X).fit(
                cov_type="HAC",
                cov_kwds={"maxlags": lags, "use_correction": False},
                use_t=False,
            )
            row = dict(
                model=regime,
                window=window,
                rows=len(frame),
                lags=lags,
                status="exploratory",
            )
            for label, w in [("pre", [1, 0]), ("post", [1, 1]), ("change", [0, 1])]:
                contrast = np.zeros(X.shape[1])
                contrast[[1, x.shape[1] + 1]] = w
                test = model.t_test(contrast)
                row[label] = test.effect.item()
                row[label + "_lo"], row[label + "_hi"] = test.conf_int()[0]
                row[label + "_p"] = test.pvalue.item()
            rows.append(row)
    return pd.DataFrame(rows)
