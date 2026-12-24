"""EXPLORATORY (X7), added after the results were seen: why did zinc's semiconductor slope rise?

Not in docs/EXTENSION_SPEC.md. Shanghai zinc's daily return is split into three parts:

    zinc in yuan = yuan + zinc in dollars,   zinc in dollars = London zinc + Shanghai premium

Every part is regressed on the same equation, so the parts' changes add up to zinc's exactly.
"Shanghai premium" is whatever moves the Shanghai price apart from London once the yuan is
removed: China's own supply and demand, contract timing and the hours between the two closes.

London's three-month price is fixed about five hours after the Shanghai close. Each London
window therefore covers the same US sessions as the Shanghai row, plus Europe's morning.

The energy-crisis window was chosen after the results were seen, from dated smelter news
(Nyrstar's cuts of September and October 2021, Budel's idling of September 2022). Variants
are reported because the choice is a judgement.
"""
import matplotlib as mpl
import numpy as np
import pandas as pd

from copper_ai import ext_data as d
from copper_ai import ext_stats as s
from copper_ai import plots
from copper_ai.ext_horizons import estimate, slopes
from copper_ai.ext_zinc import _figure, _forest
from copper_ai.model import CONTROLS
from copper_ai.paths import FIGURES, POST_DATE, TABLES

CRISIS = {"crisis": ("2021-09-01", "2022-12-31"),   # main: September 2021 to December 2022
          "crisis_pre": ("2021-09-01", "2022-11-29"),  # ends before the break, so no post rows are lost
          "crisis_core": ("2021-10-01", "2022-09-30")}
PARTS = {"zn_ret": "Shanghai zinc (yuan)", "yuan": "Yuan per dollar", "zn_usd": "Shanghai zinc in dollars",
         "lme_zn": "London zinc", "zn_prem": "Shanghai premium over London",
         "cu_ret": "Shanghai copper (yuan)", "cu_usd": "Shanghai copper in dollars", "lme_cu": "London copper",
         "cu_prem": "Shanghai copper premium", "al_ret": "Shanghai aluminium (yuan)", "al_usd": "Shanghai aluminium in dollars",
         "lme_al": "London aluminium", "al_prem": "Shanghai aluminium premium",
         "cu - zn": "Copper minus zinc (Shanghai)", "lme_cu - lme_zn": "Copper minus zinc (London)"}
METALS = ("zn", "cu", "al")
PLACEBOS = ("2020-01-01", "2021-01-01", "2021-06-01")


def panel() -> pd.DataFrame:
    """Daily rows where London fixed on both dates of the Shanghai window."""
    p = d.panel("daily").copy()
    p["yuan"] = d.yuan(p)
    for m in METALS:
        p[f"lme_{m}"] = d.lme_window(p, m)
        p[f"{m}_usd"] = p[f"{m}_ret"] - p["yuan"]
        p[f"{m}_prem"] = p[f"{m}_usd"] - p[f"lme_{m}"]
    p["lme_cu - lme_zn"] = p["lme_cu"] - p["lme_zn"]
    return p.dropna(subset=["yuan", *[f"lme_{m}" for m in METALS]])


def drop(p: pd.DataFrame, window: tuple[str, str]) -> pd.DataFrame:
    return p[(p.index < window[0]) | (p.index > window[1])]


def parts(p: pd.DataFrame) -> pd.DataFrame:
    """Pre slope, post slope and change for every part, on the full sample and without each crisis window."""
    rows = []
    for sample, q in {"full": p, **{k: drop(p, w) for k, w in CRISIS.items()}}.items():
        for dep in PARTS:
            rows += [r | {"sample": sample, "model": "as planned"} for r in slopes(q, dep, "daily")]
        for dep, extra, model in (("zn_ret", ["yuan"], "yuan added"), ("cu - zn", ["yuan"], "yuan added"),
                                  ("zn_ret", ["ttf_ret", "wti_ret"], "gas and oil added")):
            w = q.dropna(subset=extra)
            X = s.design(w, ["semi_ret"], controls=[*CONTROLS, *extra])
            rows.append(estimate(w[dep], X, {"semi_ret_x_post": 1.0}, "daily", quantity="gamma", dependent=dep)
                        | {"sample": sample, "model": model})
    return pd.DataFrame(rows).assign(status="exploratory")


def _slope(q: pd.DataFrame, dep: str) -> dict:
    X = q[["semi_ret", *CONTROLS]].assign(const=1.0)
    return s.contrast(s.fit(q[dep], X), {"semi_ret": 1.0})


def yearly(p: pd.DataFrame) -> pd.DataFrame:
    """Semiconductor slope within each calendar year, no break."""
    rows = [{"year": y, "dependent": dep, **_slope(q, dep)}
            for y, q in p.groupby(p.index.year) for dep in ("zn_ret", "lme_zn", "lme_cu", "yuan", "zn_prem")]
    return pd.DataFrame(rows).assign(status="exploratory")


def passthrough(p: pd.DataFrame) -> pd.DataFrame:
    """Does the Shanghai-London gap follow the yuan? Full pass-through would give a slope of 1."""
    rows = []
    for m in METALS:
        gap = p[f"{m}_ret"] - p[f"lme_{m}"]
        r = s.fit(gap, p[["yuan"]].assign(const=1.0))
        rows.append({"metal": m, **s.contrast(r, {"yuan": 1.0}), "r2": r.rsquared})
    return pd.DataFrame(rows).assign(status="exploratory")


def placebos(p: pd.DataFrame) -> pd.DataFrame:
    """False break dates in the pre-ChatGPT data, for London and Shanghai zinc."""
    pre = p[p.index < pd.Timestamp(POST_DATE)]
    rows = []
    for c in PLACEBOS:
        X = s.design(pre, ["semi_ret"], post=d.post(pre, c))
        rows += [estimate(pre[dep], X, {"semi_ret_x_post": 1.0}, "daily", cutoff=c, dependent=dep) for dep in ("zn_ret", "lme_zn")]
    return pd.DataFrame(rows).assign(status="exploratory")


def regimes(p: pd.DataFrame, window: int = 63) -> pd.DataFrame:
    """Zinc's slope on days when stocks and bonds had been falling together (trailing correlation < 0) and on others."""
    corr = p["spx_ret"].rolling(window).corr(p["d_ust10"]).shift(1)  # known before the day
    q = p.assign(inflation=corr < 0)[corr.notna()]
    rows = [{"period": "post" if post else "pre", "regime": "stocks and bonds falling together" if infl else "other",
             "dependent": dep, **_slope(g, dep)}
            for (post, infl), g in q.groupby([q["post"] == 1, "inflation"]) for dep in ("zn_ret", "lme_zn")]
    return pd.DataFrame(rows).assign(status="exploratory")


def plot(parts_table: pd.DataFrame, yearly_table: pd.DataFrame, out_dir=FIGURES):
    keys = ["zn_ret", "yuan", "lme_zn", "zn_prem"]
    t = parts_table[(parts_table.model == "as planned") & (parts_table.quantity == "gamma")]
    with mpl.rc_context(plots.STYLE):
        fig, (left, right) = _figure(6.8, 3.0, ncols=2, gridspec_kw={"width_ratios": [1, 1.25]})
        _forest(left, [PARTS[k] for k in keys],
                [(label, colour, marker, off, t[t["sample"] == sample].set_index("dependent").loc[keys])
                 for label, sample, colour, marker, off in (("Full sample", "full", plots.BLUE, "o", -0.15),
                                                            ("Energy crisis dropped", "crisis", plots.ORANGE, "D", 0.15))])
        left.set_xlabel("Change after 30 Nov 2022, 95% interval", fontsize=8)
        left.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncols=1, frameon=False, borderaxespad=0)
        for dep, label, colour, marker, off in (("zn_ret", "Shanghai zinc", plots.BLUE, "o", -0.2),
                                                ("lme_zn", "London zinc", plots.ORANGE, "D", 0),
                                                ("lme_cu", "London copper", plots.INK_MUTED, "s", 0.2)):
            y = yearly_table[yearly_table.dependent == dep]
            right.errorbar(y.year + off, y.estimate, yerr=[y.estimate - y.lower, y.upper - y.estimate], fmt=marker,
                           color=colour, markersize=4, elinewidth=1, label=label, markeredgecolor="white", markeredgewidth=0.5)
        right.axhline(0, color=plots.INK_MUTED, linewidth=0.8)
        right.axvline(2022.5, color=plots.INK_MUTED, linewidth=0.9, linestyle=(0, (5, 3)))
        right.set_xticks(range(2018, 2027), [f"{y % 100:02d}" for y in range(2018, 2027)])
        right.set_xlabel("Year (20xx)", fontsize=8)
        right.set_ylabel("Slope per 1% chip move (pct. points)", fontsize=8)
        right.grid(axis="y", color=plots.GRID, linewidth=0.5)
        right.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncols=3, frameon=False, borderaxespad=0, columnspacing=0.8,
                     handletextpad=0.2)
        return plots._save(fig, out_dir, "ext_zinc_parts")


def run() -> dict[str, pd.DataFrame]:
    p = panel()
    out = {"ext_x7_parts": parts(p), "ext_x7_yearly": yearly(p), "ext_x7_passthrough": passthrough(p),
           "ext_x7_placebos": placebos(p), "ext_x7_regimes": regimes(p)}
    for name, table in out.items():
        table.to_csv(TABLES / f"{name}.csv", index=False)
    plot(out["ext_x7_parts"], out["ext_x7_yearly"])
    return out
