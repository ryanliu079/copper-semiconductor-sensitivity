"""Turn the extension tables into LaTeX values and build reports/supplementary_report.pdf."""
import json
import subprocess
import tempfile
from pathlib import Path

import pandas as pd

from copper_ai.paths import ROOT, TABLES

DEP = {"cu": "cu", "cu - basket4": "b4", "cu - zn": "zn", "cu - al": "al", "cu - basket5": "b5", "zn": "zinc",
       "zn - basket4": "zincb4", "basket4": "basket"}
X7 = {"zn_ret": "zn", "yuan": "fx", "zn_usd": "znusd", "lme_zn": "lzn", "zn_prem": "znprem", "cu_ret": "cu",
      "cu_usd": "cuusd", "lme_cu": "lcu", "cu_prem": "cuprem", "al_ret": "al", "al_usd": "alusd", "lme_al": "lal",
      "al_prem": "alprem", "cu - zn": "cuzn", "lme_cu - lme_zn": "lcuzn"}
X7_MODEL = {"as planned": "", "yuan added": ".fx", "gas and oil added": ".energy"}
LABEL = {"cu": "Copper", "cu - basket4": "Copper $-$ four metals", "zn": "Zinc"}


def _num(x: float, digits: int = 3) -> str:
    return f"{x:+.{digits}f}"


def values(tables: Path = TABLES) -> dict[str, str]:
    """Every data-derived number in the report, keyed by name, plus `<key>.ci` for intervals."""
    def read(name):
        return pd.read_csv(tables / f"ext_{name}.csv")

    out: dict[str, str] = {}

    def put(key, r, digits=3):
        out[key] = _num(r["estimate"], digits)
        out[key + ".ci"] = f"{_num(r['lower'], digits)} to {_num(r['upper'], digits)}"

    for _, r in read("f1_all").iterrows():
        put(f"h.{DEP[r.dependent]}.{r.freq}.{r.quantity.split()[0]}", r)
    v = read("f1_variants")
    for _, r in v[v.variant.str.contains("Wednesday") & (v.quantity == "gamma")].iterrows():
        put(f"wed.{DEP[r.dependent]}", r)
    for _, r in v[v.variant.str.startswith("no S&P") & (v.quantity == "gamma")].iterrows():
        put(f"nospx.{DEP[r.dependent]}.{r.freq}", r)
    for _, r in read("f1_placebos").iterrows():
        put(f"plac.{DEP[r.dependent]}.{r.freq}.{r.cutoff[:4]}", r)
    for _, r in read("f1_horizon_differences").iterrows():
        put(f"diff.{DEP[r.dependent]}.{r.comparison.split()[0]}.{r.quantity.split()[0]}", r)
    for _, r in read("f2_gross").iterrows():
        put(f"gross.{r.factor}.{DEP[r.dependent]}.{r.freq}.{r.quantity.split()[0]}", r)
    for _, r in read("f2_joint").iterrows():
        out[f"joint.{r.model.replace(' ', '')}.{DEP[r.dependent]}.{r.freq}"] = f"{r.p:.3f}"
    c = read("f2_collinearity")
    c = c[c.freq == "daily"]
    for _, r in c[c.measure == "correlation"].iterrows():
        out[f"corr.{r['item'].replace(' and ', '.')}.{r.regime}"] = f"{r.value:.2f}"
    for _, r in c[c.measure.str.lower().str.contains("vif|inflation")].iterrows():
        out[f"vif.{r.model}.{r['item']}.{r.regime}"] = f"{r.value:.0f}"
    lag = read("f3_lags")
    for _, r in lag[lag.quantity.str.startswith("lead")].iterrows():
        put(f"lead.{DEP[r.dependent]}.{r.freq}.{r.quantity.split()[2]}", r)
    for _, r in read("f3_joint").iterrows():
        out[f"lagjoint.{DEP[r.dependent]}.{r.freq}"] = f"{r.p:.2f}"
    for _, r in read("f4_spurious").iterrows():
        k = f"spur.{r.dependent}.{r['index']}.{r.freq}"
        out[k], out[k + ".growth"] = f"{r.level_corr:.2f}", f"{r.growth_corr:.2f}"
        out[k + ".share"] = f"{100 * r.share_random_walks_at_least:.0f}"
    gh = read("f4_gregory_hansen")
    out["gh.cu.semi.weekly.min"] = f"{gh[(gh.dependent == 'cu') & (gh['index'] == 'semi') & (gh.freq == 'weekly')].p.min():.3f}"
    for _, r in read("f4_breaks").iterrows():
        k = f"brk.{r.factor}.{DEP[r.dependent]}"
        day = pd.Timestamp(r.best_date)
        out[k], out[k + ".p"] = f"{day.day} {day:%B %Y}", f"{r.p:.2f}"
    co = read("f4_cointegration")
    co = co[co.test.str.startswith("Engle") & (co.direction == "metal on index")]
    for _, r in co.iterrows():
        kind = "ct" if "trend" in r.test else "c"
        out[f"eg.{r.dependent}.{r['index']}.{r.freq}.{kind}"] = f"{r.p:.3f}"
    jo = read("f4_cointegration")
    jo = jo[jo.test.str.startswith("Johansen")]
    for _, r in jo.iterrows():
        out[f"jo.{r.dependent}.{r['index']}.{r.freq}"] = f"{r.statistic:.1f}"
        out["jo.crit"] = f"{r.crit_5pct:.1f}"
    for _, r in read("f5_factors").iterrows():
        if r.model == "replaces semi":
            put(f"fac.{r.test}.{DEP[r.dependent]}", r)
        else:
            put(f"add.{r.test}.{DEP[r.dependent]}", r)
    for _, r in read("f5_fundamentals").iterrows():
        put(f"fund.{r.test[0]}.{DEP[r.dependent]}.{r.fundamentals}", r)
        out[f"fund.{r.test[0]}.n"] = f"{int(r.n)}"
    for _, r in read("f5_macro").iterrows():
        put(f"macro.{DEP[r.dependent]}.{r.fundamentals}", r)
    for _, r in read("f5_low_stock").iterrows():
        put(f"low.{r.test}.{DEP[r.dependent]}", r)
    for _, r in read("f5_macro_means").iterrows():
        out[f"mean.{r.series}.before"], out[f"mean.{r.series}.after"] = f"{r.mean_before:,.1f}", f"{r.mean_after:,.1f}"
    for _, r in read("x1_gross").iterrows():
        put(f"x1.{r.factor}.{DEP[r.dependent]}.{r.check.split()[0]}{r.check[-10:-6] if 'placebo' in r.check else ''}", r)
    for _, r in read("x2_lags").iterrows():
        put("x2." + {"as": "planned", "weeks": "wed", "nickel": "noni", "copper": "al"}.get(
            r.check.split()[0], "plac" + r.check[8:12]), r)
    for _, r in read("x4_leads").iterrows():
        put(f"x4.{DEP[r.dependent]}.{r.freq}.{r.quantity.split()[0]}", r)
    x5 = read("x5_one_week")
    for _, r in x5[x5.check.str.startswith("without")].iterrows():
        put(f"x5.{DEP[r.dependent]}", r)
        out[f"x5.{DEP[r.dependent]}.p"] = f"{r.p:.3f}"
    x6 = read("x6_johansen")
    for lags, g in x6.groupby("lags"):
        out[f"x6.{lags}.min"], out[f"x6.{lags}.max"] = f"{g.p.min():.2f}", f"{g.p.max():.2f}"
    for _, r in read("x3_april").iterrows():
        out[f"april.{r.check}"] = f"{r.mean_correlation:.2f}"
    for _, r in read("x7_parts").iterrows():
        put(f"x7.{X7[r.dependent]}.{r['sample']}.{r.quantity.split()[0]}{X7_MODEL[r.model]}", r)
    yr = read("x7_yearly")
    for _, r in yr.iterrows():
        out[f"x7y.{X7[r.dependent]}.{r.year}"] = _num(r.estimate)
    for dep, g in yr.groupby("dependent"):
        for half, h in (("pre", g[g.year <= 2022]), ("post", g[g.year >= 2023])):
            out[f"x7y.{X7[dep]}.{half}.min"], out[f"x7y.{X7[dep]}.{half}.max"] = _num(h.estimate.min()), _num(h.estimate.max())
    for _, r in read("x7_passthrough").iterrows():
        put(f"x7pt.{r.metal}", r, digits=2)
    for _, r in read("x7_placebos").iterrows():
        put(f"x7pl.{X7[r.dependent]}.{r.cutoff[:7]}", r)
    for _, r in read("x7_regimes").iterrows():
        put(f"x7rg.{r.period}.{'infl' if r.regime != 'other' else 'other'}.{X7[r.dependent]}", r)
    out["x7.n"] = f"{int(read('x7_parts').n.max()):,}"
    p = read("primary_all")
    for _, r in p[p.test == "N1 gamma_NDX"].iterrows():
        put(f"n1.{DEP[r.dependent]}", r)
    for _, r in p[p.family == "F3"].iterrows():
        put(f"f3.{DEP[r.dependent]}.{r.freq}", r)
    for _, r in p[p.test.str.startswith("semi with")].iterrows():
        put("f5.survive", r)
        out["f5.survive.holm"], out["f5.survive.bh"] = f"{r.p_holm:.3f}", f"{r.p_bh:.3f}"
    lagw = p[(p.family == "F3") & (p.freq == "weekly") & (p.dependent == "cu - basket4")].iloc[0]
    out["f3.b4.weekly.holm"], out["f3.b4.weekly.bh"] = f"{lagw.p_holm:.3f}", f"{lagw.p_bh:.3f}"
    f1 = p[p.family == "F1"]
    out["mde.min"], out["mde.max"] = f"{f1.mde80.min():.2f}", f"{f1.mde80.max():.2f}"
    out["pow.min"], out["pow.max"] = f"{100 * f1['power_0.05'].min():.0f}", f"{100 * f1['power_0.05'].max():.0f}"
    b4 = f1[(f1.dependent == "cu - basket4") & (f1.freq == "weekly")].iloc[0]
    out["f1.b4.weekly.p"], out["f1.b4.weekly.holm"] = f"{b4.p:.3f}", f"{b4.p_holm:.2f}"
    for f, g in read("f1_all").groupby("freq"):
        out[f"n.{f}"] = f"{int(g.n.iloc[0]):,}"
    return out


NAMES = {
    "gamma_SOX": "Change in semiconductor slope", "N1 gamma_NDX": "Nasdaq-100 in place of semiconductors",
    "N2 gamma_SOX": "Both included: semiconductors", "N2 gamma_NDX": "Both included: Nasdaq-100",
    "cumulative change, lags 0-5": "Cumulative, lags 0--5", "cumulative change, lags 0-4": "Cumulative, lags 0--4",
    "Engle-Granger ct, copper on SOX": "Cointegration with semiconductors",
    "Engle-Granger ct, copper on Nasdaq Composite": "Cointegration with Nasdaq Composite",
    "xli replaces semi": "Industrials (XLI) in place of semiconductors",
    "pave replaces semi": "Infrastructure (PAVE) in place of semiconductors",
    "xlb replaces semi": "Materials (XLB) in place of semiconductors",
    "semi with xli, pave, xlb added": "Semiconductors, with all three added",
    "china infrastructure added": "Chinese infrastructure index added",
}


def primary_rows(tables: Path = TABLES) -> str:
    p = pd.read_csv(tables / "ext_primary_all.csv")
    lines, family = [], None
    for r in p.itertuples():
        if family not in (None, r.family):
            lines.append(r"\addlinespace")
        family = r.family
        if family == "F4":
            est, ci = f"$t={r.statistic:.2f}$", "n/a"
            read = "no link found" if r.p_holm >= 0.05 else "link"
        else:
            est, ci = f"${_num(r.estimate, 3)}$", f"${_num(r.lower, 3)}$ to ${_num(r.upper, 3)}$"
            read = {"rise": "rise", "left open": "left open", "meaningful rise challenged": "rise challenged"}[r.reading]
        mde = "n/a" if pd.isna(r.mde80) else f"{r.mde80:.2f}"
        lines.append(f"{family} & {NAMES[r.test]} & {LABEL[r.dependent]} & {r.freq} & {est} & {ci} & {r.p:.3f} & "
                     f"{r.p_holm:.3f} & {mde} & {int(r.n):,} & {read}" + r"\\")
    return "\n".join(lines) + "\n"


def suitability_rows(tables: Path = TABLES) -> str:
    names = {"zn": "Zinc", "al": "Aluminium", "pb": "Lead", "ni": "Nickel", "sn": "Tin", "basket4": "Four-metal basket"}
    s = pd.read_csv(tables / "ext_f5_suitability.csv")
    return "\n".join(
        f"{names[r.dependent]} & {r.corr_cu_pre:.2f} & ${_num(r.estimate, 3)}$ & ${_num(r.lower, 3)}$ to ${_num(r.upper, 3)}$ & "
        f"{r.stable_slopes_p:.3f} & {'yes' if r.suitable else 'no'}" + r"\\" for r in s.itertuples()) + "\n"


def check_narrative(tables: Path = TABLES) -> None:
    """Stop if a written conclusion no longer matches the tables."""
    def read(name):
        return pd.read_csv(tables / f"ext_{name}.csv")

    p = read("primary_all")
    verdict = json.loads((tables / "ext_verdict.json").read_text())
    f = {k: g for k, g in p.groupby("family")}
    g = read("f2_gross")
    g = g[(g.quantity == "gamma") & (g.freq == "daily")].set_index(["factor", "dependent"])
    x = read("x1_gross").set_index(["check", "factor", "dependent"])
    lag, wed = read("x2_lags").set_index("check"), read("f1_variants")
    wed = wed[wed.variant.str.contains("Wednesday") & wed.quantity.eq("gamma") & wed.dependent.eq("cu - basket4")].iloc[0]
    suit = read("f5_suitability").set_index("dependent")
    coint = read("f4_cointegration")
    breaks, multi = read("f4_breaks"), read("f4_multiple_breaks")
    fund = pd.concat([read("f5_fundamentals"), read("f5_macro")])
    lagw = f["F3"][(f["F3"].dependent == "cu - basket4") & (f["F3"].freq == "weekly")].iloc[0]
    low = read("f5_low_stock").query("test == 'semi_x_low' and dependent == 'zn'").iloc[0]
    weekly_spx = read("f2_gross").query("factor == 'SPX' and dependent == 'cu' and freq == 'weekly' and quantity == 'gamma'").iloc[0]
    fac = read("f5_factors").query("model == 'replaces semi'").set_index(["test", "dependent"])
    week = read("x5_one_week").query("dependent == 'cu - basket4' and check != 'all weeks'").iloc[0]
    nxt = read("f3_lags").query("dependent == 'cu' and freq == 'daily' and quantity == 'lead 1 post slope'").iloc[0]
    x7 = read("x7_parts").set_index(["sample", "model", "quantity", "dependent"])
    g7 = lambda dep, sample="full", model="as planned", q="gamma": x7.loc[(sample, model, q, dep)]
    yr7 = read("x7_yearly").query("dependent == 'lme_zn'")
    rg7 = read("x7_regimes").set_index(["period", "regime", "dependent"])
    pl7 = read("x7_placebos").set_index(["cutoff", "dependent"])
    crises = [k for k in x7.index.get_level_values("sample").unique() if k != "full"]
    claims = {
        "X7 zinc rise holds in dollars": g7("zn_usd").lower > 0,
        "X7 yuan change small and positive": 0 < g7("yuan").lower and g7("yuan").estimate < 0.03,
        "X7 gaps barely follow the yuan": (read("x7_passthrough").upper < 0.5).all(),
        "X7 zinc rise unclear without the crisis, every window": all(g7("zn_ret", k).lower < 0 < g7("zn_ret", k).upper for k in crises),
        "X7 post slope barely moves without the crisis": abs(g7("zn_ret", "crisis", q="post slope").estimate
                                                             - g7("zn_ret", q="post slope").estimate) < 0.01,
        "X7 premium change vanishes without the crisis": abs(g7("zn_prem", "crisis").estimate) < 0.01,
        "X7 London zinc negative each year before, positive after": (yr7[yr7.year <= 2022].estimate < 0).all()
                                                                     and (yr7[yr7.year >= 2023].estimate > 0).all(),
        "X7 energy prices leave zinc unchanged": abs(g7("zn_ret", model="gas and oil added").estimate - g7("zn_ret").estimate) < 0.01,
        "X7 negative pre slope on ordinary days": rg7.loc[("pre", "other", "zn_ret"), "upper"] < 0
                                                   and rg7.loc[("pre", "stocks and bonds falling together", "zn_ret"), "lower"] < 0
                                                   < rg7.loc[("pre", "stocks and bonds falling together", "zn_ret"), "upper"],
        "X7 June 2021 false break falls": pl7.loc[("2021-06-01", "zn_ret"), "upper"] < 0,
        "X7 copper minus zinc still negative without the crisis": g7("cu - zn", "crisis").estimate < -0.05
                                                                  and g7("lme_cu - lme_zn", "crisis").upper < 0,
        "X7 London copper fall unclear": g7("lme_cu", "crisis").lower < 0 < g7("lme_cu", "crisis").upper,
        "verdict": verdict["verdict"] == "left open",
        "F1 positive, none survives Holm": (f["F1"].estimate > 0).all() and (f["F1"].p_holm > 0.05).all(),
        "F2 all include zero": ((f["F2"].lower < 0) & (f["F2"].upper > 0)).all(),
        "F3 only the weekly basket": [(r.dependent, r.freq) for r in f["F3"].itertuples() if r.p_holm < 0.05]
                                     == [("cu - basket4", "weekly")] and lagw.estimate > 0 and lagw.p_bh > 0.05,
        "F3 lags alone unclear": read("f3_joint").set_index(["dependent", "freq"]).at[("cu - basket4", "weekly"), "p"] > 0.05,
        "F3 holds against aluminium": lag.at["copper minus aluminium", "lower"] > 0,
        "low-stock difference not detected": low.lower < 0 < low.upper,
        "weekly S&P change unclear": weekly_spx.lower < 0 < weekly_spx.upper,
        "zinc's S&P exposure rose": x.at[("full sample", "SPX", "zn"), "lower"] > 0,
        "copper fell against XLI and PAVE": (fac.loc[[("xli", "cu"), ("pave", "cu")], "upper"] < 0).all(),
        "weekly four-metal change survives dropping one week": week.lower > 0,
        "planned next-session slope positive": nxt.lower > 0,
        "F4 none": (f["F4"].p_holm > 0.05).all() and f["F4"].both_i1.all(),
        "F5 only the surviving semiconductor change": f["F5"][f["F5"].p_holm < 0.05].test.tolist() == ["semi with xli, pave, xlb added"],
        "gross broad rises": all(g.at[(k, dep), "lower"] > 0 for k in ("SPX", "NDX") for dep in ("cu", "cu - basket4")),
        "gross semiconductors unclear": g.at[("SOX", "cu"), "lower"] < 0 < g.at[("SOX", "cu"), "upper"],
        "gross holds without April 2025": all(x.at[("without April 2025", k, "cu"), "lower"] > 0 for k in ("SPX", "NDX")),
        "S&P rise weakens without big days": x.at[("largest 1% of index moves dropped", "SPX", "cu"), "lower"] < 0,
        "Nasdaq rise survives without big days": x.at[("largest 1% of index moves dropped", "NDX", "cu"), "lower"] > 0,
        "gross placebos include zero": all(x.at[(f"placebo {y}-01-01", k, "cu"), "lower"] < 0 < x.at[(f"placebo {y}-01-01", k, "cu"), "upper"]
                                           for y in (2020, 2021) for k in ("SPX", "NDX")),
        "weekly lag result fragile": lag.at["weeks end Wednesday", "lower"] < 0 and lag.at["nickel left out", "lower"] < 0,
        "weekly F1 fragile": wed.lower < 0,
        "only aluminium suitable": suit.index[suit.suitable].tolist() == ["al"],
        "no single break": (breaks.p > 0.05).all(),
        "short-window Johansen is mixed": (lambda j: j.index[j.statistic > j.crit_5pct].tolist())(
            coint[coint.test.str.startswith("Johansen") & coint.freq.eq("weekly") & coint.dependent.isin(["cu", "cu_lme"])]
            .assign(k=lambda t: t.dependent + "/" + t["index"]).set_index("k").sort_index()) == ["cu/comp", "cu/semi", "cu_lme/comp"],
        "Johansen fades with one lag": (read("x6_johansen").query("lags == 1").p > 0.05).all(),
        "lead changes with the S&P lead": (lambda t: (t.lower > 0).all())(
            read("x4_leads").query("quantity == 'change' and freq == 'daily' and dependent in ['cu', 'cu - basket4']")),
        "weekly leads unclear": (lambda t: ((t.lower < 0) & (t.upper > 0)).all())(
            read("x4_leads").query("quantity == 'change' and freq == 'weekly'")),
        "no multiple break": multi.loc[multi.chosen, "n_breaks"].tolist() == [0],
        "fundamentals intervals include zero": ((fund.lower < 0) & (fund.upper > 0)).all(),
    }
    failed = [k for k, ok in claims.items() if not ok]
    if failed:
        raise ValueError("Review the supplementary report's wording for: " + "; ".join(failed))


def build_pdf(tables: Path = TABLES) -> None:
    check_narrative(tables)
    body = "".join(rf"\expandafter\def\csname ext@{k}\endcsname{{{v}}}" + "\n" for k, v in values(tables).items())
    (tables / "ext_report_values.tex").write_text(body)
    (tables / "ext_primary_rows.tex").write_text(primary_rows(tables))
    (tables / "ext_suitability_rows.tex").write_text(suitability_rows(tables))
    with tempfile.TemporaryDirectory() as tmp:
        for _ in range(2):
            done = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f"-output-directory={tmp}",
                                   "supplementary_report.tex"], cwd=ROOT / "reports", capture_output=True, text=True, errors="replace")
            if done.returncode:
                raise RuntimeError(done.stdout[-1500:])
        log = (Path(tmp) / "supplementary_report.log").read_text(errors="replace")
        if "Overfull \\hbox" in log:
            raise ValueError("Overfull line in the supplementary report:\n" + log[log.index("Overfull"):][:300])
        (ROOT / "reports/supplementary_report.pdf").write_bytes((Path(tmp) / "supplementary_report.pdf").read_bytes())
