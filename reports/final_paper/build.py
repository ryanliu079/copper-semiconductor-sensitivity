"""Build the final paper and the two-page brief from the project's result tables.

    python reports/final_paper/build.py            # check data copies, numbers, claims, then build the PDFs
    python reports/final_paper/build.py --refresh  # first copy the tables again from outputs/

No estimation happens here. Every number in the paper comes from a file in data/, which is a byte
copy of a table in outputs/ produced by scripts/run_all.py, scripts/run_extensions.py,
scripts/run_transmission.py or scripts/run_london.py. data/SOURCES.csv records each copy's path,
the last commit that changed it and its SHA-256. The build stops if
  - a copy no longer matches its source in outputs/,
  - a written claim no longer matches the tables (claims()), or
  - a number disagrees with the report it was first published in (crosscheck()).
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import matplotlib as mpl
import numpy as np
import pandas as pd
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA, FIGS = HERE / "data", HERE / "figures"

COPPER_TABLES = ["main_regression", "robustness", "report_stats", "exploratory_baskets", "exploratory_breaks",
                 "exploratory_cper", "effect_size", "case_study_returns", "ext_primary_all", "ext_f1_all",
                 "ext_f1_variants", "ext_f2_collinearity", "ext_f2_gross", "ext_f3_lags", "ext_f4_spurious", "ext_f4_breaks",
                 "ext_f5_suitability", "ext_x1_gross", "ext_x2_lags", "ext_x4_leads", "ext_x7_parts", "ext_x7_yearly",
                 "ext_x7_passthrough", "ext_x7_placebos", "ext_x7_regimes"]
SOURCES = {**{f"{t}.csv": (ROOT, f"outputs/tables/{t}.csv") for t in COPPER_TABLES},
           "verdict.json": (ROOT, "outputs/tables/verdict.json"),
           "ext_verdict.json": (ROOT, "outputs/tables/ext_verdict.json"),
           "rolling_sensitivity.pdf": (ROOT, "outputs/figures/rolling_sensitivity.pdf"),
           "copper_gold_correlation.pdf": (ROOT, "outputs/figures/copper_gold_correlation.pdf"),
           **{f"{t}.csv": (ROOT, f"outputs/tables/{t}.csv") for t in ("timing_results", "timing_clock", "london_timing")}}
# Text of the reports where these numbers were first published, used only by crosscheck().
REPORTS = {"original": (ROOT, "outputs/tables/report_values.tex"), "supplement": (ROOT, "reports/supplementary_report.pdf"),
           "transmission": (ROOT, "reports/transmission.md"), "london": (ROOT, "reports/london_timing.md"),
           "synthesis": (ROOT, "reports/synthesis.md")}

BLUE, ORANGE, GREY, INK, GRID = "#257de0", "#f47230", "#666666", "#191919", "#e4e4e4"
STYLE = {"font.family": "DejaVu Sans", "font.size": 8, "axes.edgecolor": GREY, "axes.labelcolor": INK,
         "xtick.color": GREY, "ytick.color": GREY, "axes.titlesize": 8.5, "legend.fontsize": 7.5}


# ---------- data copies ----------

def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _commit(rel: str) -> str:
    """Last commit that changed the file (empty if it has uncommitted changes or git is unavailable)."""
    dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--", rel], capture_output=True, text=True)
    if dirty.returncode or dirty.stdout.strip():
        return "uncommitted"
    done = subprocess.run(["git", "-C", str(ROOT), "log", "-1", "--format=%h", "--", rel], capture_output=True, text=True)
    return done.stdout.strip() or "unknown"


def refresh() -> None:
    """Copy every source table from outputs/ into data/ and record where it came from."""
    DATA.mkdir(exist_ok=True)
    rows = []
    for name, (repo, rel) in SOURCES.items():
        src = repo / rel
        shutil.copyfile(src, DATA / name)
        rows.append({"file": name, "path": rel, "commit": _commit(rel), "sha256": _sha(src)})
    pd.DataFrame(rows).to_csv(DATA / "SOURCES.csv", index=False)


def verify_copies() -> list[str]:
    """Each copy must match its recorded hash and its source in outputs/."""
    notes = []
    for r in pd.read_csv(DATA / "SOURCES.csv").itertuples():
        if _sha(DATA / r.file) != r.sha256:
            raise ValueError(f"{r.file} was changed after it was copied")
        src = ROOT / r.path
        if not src.exists():
            notes.append(f"{r.file}: {r.path} is missing, copy used as recorded")
        elif _sha(src) != r.sha256:
            raise ValueError(f"{r.file} differs from {src}; rerun with --refresh after checking why")
    return notes


# ---------- numbers ----------

def read(name: str) -> pd.DataFrame:
    return pd.read_csv(DATA / f"{name}.csv")


def num(x: float, d: int = 3) -> str:
    return f"{x:+.{d}f}".replace("-", "-")


def values() -> dict[str, str]:
    out: dict[str, str] = {}

    def put(key, est, lo=None, hi=None, d=3, scale=1.0):
        out[key] = num(est * scale, d)
        if lo is not None:
            out[key + ".ci"] = f"{num(lo * scale, d)} to {num(hi * scale, d)}"

    def row(key, r, d=3, scale=1.0, cols=("estimate", "lower", "upper")):
        put(key, r[cols[0]], r[cols[1]], r[cols[2]], d, scale)

    # Original pre-registered daily test
    m = read("main_regression").set_index("term")
    row("o.main", m.loc["semi_x_post"], cols=("coef", "lower", "upper"))
    row("o.spx", m.loc["spx_ret_x_post"], cols=("coef", "lower", "upper"))
    st = read("report_stats").set_index("name")["value"]
    out["o.pre"] = num(float(st["pre_sensitivity_cu_minus_zn_estimate"]))
    put("o.post", float(st["post_sensitivity_cu_minus_zn_estimate"]), float(st["post_sensitivity_cu_minus_zn_lower"]),
        float(st["post_sensitivity_cu_minus_zn_upper"]))
    out["o.n"], out["o.npre"], out["o.npost"] = (f"{int(float(st[k])):,}" for k in ("n_obs", "n_pre", "n_post"))
    out["o.peak"] = f"{float(st['rolling_peak']):.2f}"
    out["o.peakdate"] = pd.Timestamp(st["rolling_peak_date"]).strftime("%B %Y")
    out["o.mde"] = f"{float(st['detectable_change_80pct_power']):.2f}"
    out["o.corrpre"], out["o.corrpost"] = f"{float(st['corr_semi_spx_pre']):.2f}", f"{float(st['corr_semi_spx_post']):.2f}"
    rb = read("robustness").set_index("check")
    for k, c in {"plac2020": "placebo_2020-01-01", "plac2021": "placebo_2021-01-01", "brk2025": "break_2025-01-01",
                 "al": "aluminium_base", "cu": "copper_alone", "trim": "drop_largest_1pct", "smh": "smh_factor"}.items():
        row(f"o.{k}", rb.loc[c])
    bk = read("exploratory_baskets").set_index("test")
    for k, c in {"b4": "cu - basket4 (no zn)", "znb4": "zn - basket4 (no zn)", "zn": "zn alone", "alalone": "al alone",
                 "b5": "cu - basket5"}.items():
        row(f"o.{k}", bk.loc[c])
    out["o.znshare"] = f"{100 * bk.loc['zn - basket4 (no zn)', 'estimate'] / -m.loc['semi_x_post', 'coef']:.0f}"
    cp = read("exploratory_cper").set_index("test")
    for k, c in {"key": "key", "tariff": "check_no_tariff_window", "p2020": "descriptive_placebo_2020-01-01",
                 "p2021": "descriptive_placebo_2021-01-01"}.items():
        row(f"o.cper.{k}", cp.loc[c])
    br = read("exploratory_breaks").set_index("series")
    for k, c in {"cuzn": "cu - zn", "cu": "cu alone", "zn": "zn alone"}.items():
        d = pd.Timestamp(br.loc[c, "best_date"])
        out[f"o.brk.{k}"], out[f"o.brk.{k}.p"] = f"{d.day} {d:%B %Y}", f"{br.loc[c, 'p_value']:.3f}"
    es = read("effect_size").set_index("case")
    out["o.tonnes"] = f"{es.loc['Baseline', 'extra_copper_t']:,.0f}"
    out["o.size"] = f"{es.loc['Baseline', 'price_effect_pct']:.2f}"
    out["o.sizelo"], out["o.sizehi"] = f"{es.price_effect_pct.min():.2f}", f"{es.price_effect_pct.max():.2f}"
    cs = read("case_study_returns")
    for k, (ev, first) in {"reopen": ("DeepSeek and Alphabet", "2025-02-05"), "meta": ("Meta and copper tariff", "2025-07-31"),
                           "week": ("AI sell-off", "2026-11-16"), "mon": ("AI sell-off", "2026-11-23"),
                           "wed": ("AI sell-off", "2026-11-25")}.items():
        r = cs[(cs.event == ev) & (cs.window_basis == "SHFE") & (cs.shfe_first == first)].iloc[0]
        for m_ in ("cu", "zn", "semi"):
            out[f"cs.{k}.{m_}"] = num(r[f"{m_}_log_pct"], 2)

    # Extension: primary tests
    p = read("ext_primary_all")
    f1 = p[p.family == "F1"]
    for r in f1.itertuples():
        k = f"e.f1.{'cu' if r.dependent == 'cu' else 'b4'}.{r.freq}"
        put(k, r.estimate, r.lower, r.upper)
        out[k + ".holm"], out[k + ".p"] = f"{r.p_holm:.3f}", f"{r.p:.3f}"
    out["e.mde.min"], out["e.mde.max"] = f"{f1.mde80.min():.2f}", f"{f1.mde80.max():.2f}"
    out["e.pow.min"], out["e.pow.max"] = f"{100 * f1['power_0.05'].min():.0f}", f"{100 * f1['power_0.05'].max():.0f}"
    out["e.f1.minholm"] = f"{f1.p_holm.min():.3f}"
    f2 = p[p.family == "F2"]
    out["e.f2.lo"], out["e.f2.hi"] = num(f2.estimate.min()), num(f2.estimate.max())
    lag = p[(p.family == "F3") & (p.dependent == "cu - basket4") & (p.freq == "weekly")].iloc[0]
    put("e.f3", lag.estimate, lag.lower, lag.upper)
    out["e.f3.holm"], out["e.f3.bh"] = f"{lag.p_holm:.3f}", f"{lag.p_bh:.3f}"
    for r in p[p.family == "F4"].itertuples():
        out[f"e.f4.{'semi' if 'SOX' in r.test else 'comp'}"] = f"{r.p:.3f}"
    sv = p[p.test == "semi with xli, pave, xlb added"].iloc[0]
    put("e.f5", sv.estimate, sv.lower, sv.upper)
    out["e.f5.holm"], out["e.f5.bh"] = f"{sv.p_holm:.3f}", f"{sv.p_bh:.3f}"
    out["e.nrises"] = str(int((p.reading == "rise").sum()))
    fa = read("ext_f1_all").query("quantity == 'gamma'").set_index(["dependent", "freq"])
    for f in ("daily", "weekly", "monthly"):
        row(f"e.al.{f}", fa.loc[("cu - al", f)])
    v = read("ext_f1_variants").query("quantity == 'gamma'").set_index(["variant", "dependent", "freq"])
    row("e.wed.b4", v.loc[("weeks end Wednesday", "cu - basket4", "weekly")])
    row("e.wed.cu", v.loc[("weeks end Wednesday", "cu", "weekly")])
    for f in ("weekly", "monthly"):
        row(f"e.nospx.cu.{f}", v.loc[("no S&P 500", "cu", f)])
    x = read("ext_x1_gross").set_index(["check", "factor", "dependent"])
    for fac in ("SPX", "NDX", "SOX"):
        for dep, k in (("cu", "cu"), ("zn", "zn"), ("basket4", "b4"), ("cu - basket4", "cub4")):
            row(f"g.{fac}.{k}", x.loc[("full sample", fac, dep)])
            row(f"g.{fac}.{k}.trim", x.loc[("largest 1% of index moves dropped", fac, dep)])
            row(f"g.{fac}.{k}.noapr", x.loc[("without April 2025", fac, dep)])
    gr = read("ext_f2_gross").query("freq == 'daily' and dependent == 'cu'").set_index(["factor", "quantity"])
    for fac in ("SPX", "NDX", "SOX"):
        out[f"g.{fac}.cu.pre"], out[f"g.{fac}.cu.post"] = (num(gr.loc[(fac, q), "estimate"]) for q in ("pre slope", "post slope"))
    col = read("ext_f2_collinearity")
    vif = col[(col.measure == "VIF") & (col.model == "N2") & (col["item"] == "NDX") & (col.freq == "daily")].set_index("regime")["value"]
    out["e.vif.ndx"] = f"{vif.max():.0f}"
    x2 = read("ext_x2_lags").set_index("check")
    for k, c in {"wed": "weeks end Wednesday", "noni": "nickel left out", "al": "copper minus aluminium"}.items():
        row(f"e.x2.{k}", x2.loc[c])
    lead = read("ext_x4_leads").query("freq == 'daily' and quantity == 'change'").set_index("dependent")
    row("e.x4.cu", lead.loc["cu"])
    row("e.x4.b4", lead.loc["cu - basket4"])
    row("e.x4.zn", lead.loc["zn"])
    sp = read("ext_f4_spurious").set_index(["dependent", "index", "freq"])
    for idx in ("semi", "comp"):
        out[f"e.spur.{idx}"] = f"{100 * sp.loc[('cu', idx, 'monthly'), 'share_random_walks_at_least']:.0f}"
    out["e.f4brk.minp"] = f"{read('ext_f4_breaks').p.min():.2f}"
    su = read("ext_f5_suitability").set_index("dependent")
    out["e.suitable"] = ", ".join(su.index[su.suitable])
    out["e.b4.stable"] = f"{su.loc['basket4', 'stable_slopes_p']:.3f}"

    # Exploratory zinc decomposition (X7)
    x7 = read("ext_x7_parts").set_index(["sample", "model", "quantity", "dependent"])
    for dep, k in {"zn_ret": "zn", "yuan": "fx", "zn_usd": "znusd", "lme_zn": "lzn", "zn_prem": "prem", "cu - zn": "cuzn",
                   "lme_cu - lme_zn": "lcuzn", "lme_cu": "lcu"}.items():
        for sample in ("full", "crisis", "crisis_pre", "crisis_core"):
            for q, qk in (("gamma", "ch"), ("pre slope", "pre"), ("post slope", "post")):
                row(f"z.{k}.{sample}.{qk}", x7.loc[(sample, "as planned", q, dep)])
    row("z.zn.full.ch.fx", x7.loc[("full", "yuan added", "gamma", "zn_ret")])
    row("z.zn.full.ch.energy", x7.loc[("full", "gas and oil added", "gamma", "zn_ret")])
    out["z.n"] = f"{int(x7.n.max()):,}"
    yr = read("ext_x7_yearly")
    for dep, k in (("lme_zn", "lzn"), ("lme_cu", "lcu"), ("zn_ret", "zn")):
        g = yr[yr.dependent == dep]
        for half, h in (("pre", g[g.year <= 2022]), ("post", g[g.year >= 2023])):
            out[f"z.y.{k}.{half}.min"], out[f"z.y.{k}.{half}.max"] = num(h.estimate.min()), num(h.estimate.max())
    pt = read("ext_x7_passthrough").set_index("metal")
    for m_ in ("zn", "cu", "al"):
        out[f"z.pt.{m_}"] = num(pt.loc[m_, "estimate"], 2)
    pl = read("ext_x7_placebos").set_index(["cutoff", "dependent"])
    row("z.plac.jun2021", pl.loc[("2021-06-01", "zn_ret")])
    rg = read("ext_x7_regimes").set_index(["period", "regime", "dependent"])
    row("z.rg.other", rg.loc[("pre", "other", "zn_ret")])
    row("z.rg.infl", rg.loc[("pre", "stocks and bonds falling together", "zn_ret")])

    # Intraday timing (Codex), in basis points per 1% source move
    t = read("timing_results")
    main = t[(t.check == "main") & (t.status == "primary")]
    for r in main.itertuples():
        k = f"t.{r.source}.{r.window.replace('-', '')}"
        put(k + ".pre", r.pre, d=1, scale=100)
        put(k + ".post", r.post, d=1, scale=100)
        put(k, r.change, r.change_lo, r.change_hi, d=1, scale=100)
        out[k + ".holm"] = f"{r.holm:.2f}"
    out["t.minholm"] = f"{main.holm.min():.3f}"
    out["t.rows"], out["t.days"] = f"{int(main.rows.iloc[0]):,}", f"{int(main.days.iloc[0]):,}"
    s30 = t[(t.window == "0-30") & (t.source == "semi")].set_index("check")
    for k, c in {"trim": "trim", "open": "after open", "plac": "placebo", "soxx": "SOXX"}.items():
        put(f"t.semi.030.{k}", s30.loc[c, "change"], s30.loc[c, "change_lo"], s30.loc[c, "change_hi"], d=1, scale=100)
        out[f"t.semi.030.{k}.p"] = f"{s30.loc[c, 'change_p']:.3f}"
    ck = read("timing_clock").set_index(["model", "window"])
    for w in ("gap", "remaining", "full"):
        put(f"t.clock.{w}", ck.loc[("additive", w), "change"], ck.loc[("additive", w), "change_lo"],
            ck.loc[("additive", w), "change_hi"], d=1, scale=100)
    put("t.clock.rev", ck.loc[("reverse", "daytime"), "change"], ck.loc[("reverse", "daytime"), "change_lo"],
        ck.loc[("reverse", "daytime"), "change_hi"], d=1, scale=100)
    out["t.clock.n"] = f"{int(ck.loc[('additive', 'gap'), 'rows']):,}"

    # London, daily quotes only (Codex)
    lt = read("london_timing").set_index(["window", "metal"])
    for metal, k in (("lme", "lme"), ("shfe", "shfe"), ("lme_minus_shfe", "diff"), ("cash", "cash")):
        r = lt.loc[("remaining", metal)]
        put(f"l.{k}.pre", r.pre, d=1, scale=100)
        put(f"l.{k}.post", r.post, r.post_lo, r.post_hi, d=1, scale=100)
        put(f"l.{k}.ch", r.change, r.change_lo, r.change_hi, d=1, scale=100)
        out[f"l.{k}.ch.p"], out[f"l.{k}.post.p"] = f"{r.change_p:.3f}", f"{r.post_p:.3f}"
    j = lt.loc[("joint_posthoc", "lme")]
    put("l.joint.post", j.post, j.post_lo, j.post_hi, d=1, scale=100)
    r = lt.loc[("remaining", "lme")]
    out["l.n"], out["l.npre"], out["l.npost"] = f"{int(r.n):,}", f"{int(r.pre_days):,}", f"{int(r.n - r.pre_days):,}"
    out["l.nearly"] = f"{int(lt.loc[('early', 'lme'), 'n']):,}"

    out["verdict.original"] = json.loads((DATA / "verdict.json").read_text())["verdict"]
    out["verdict.ext"] = json.loads((DATA / "ext_verdict.json").read_text())["verdict"]
    return out


# ---------- claims written in the paper ----------

def claims(v: dict[str, str]) -> None:
    """Every qualitative statement in final_paper.tex that depends on the data, as a test."""
    f = lambda k: float(v[k])
    lo = lambda k: float(v[k + ".ci"].split(" to ")[0])
    hi = lambda k: float(v[k + ".ci"].split(" to ")[1])
    inc0 = lambda k: lo(k) < 0 < hi(k)
    t = read("timing_results")
    main = t[(t.check == "main") & (t.status == "primary")]
    p = read("ext_primary_all")
    yr = read("ext_x7_yearly").query("dependent == 'lme_zn'")
    c = {
        "planned verdict is challenges": v["verdict.original"] == "challenges",
        "extension verdict is left open": v["verdict.ext"] == "left open",
        "main fall below zero and below 0.05": hi("o.main") < 0,
        "copper alone, aluminium, four metals, CPER all include zero": all(inc0(k) for k in ("o.cu", "o.al", "o.b4", "o.cper.key")),
        "zinc alone rose": lo("o.zn") > 0,
        "zinc accounts for most of the fall": f("o.znshare") > 80,
        "both placebos positive and include zero": all(f(k) > 0 and inc0(k) for k in ("o.plac2020", "o.plac2021")),
        "main survives SMH, trimming, 2025 break": all(hi(k) < 0 for k in ("o.smh", "o.trim", "o.brk2025")),
        "S&P coefficient rose in main test": lo("o.spx") > 0,
        "all four F1 positive, none survives Holm": all(f(k) > 0 for k in ("e.f1.cu.weekly", "e.f1.cu.monthly", "e.f1.b4.weekly",
                                                                           "e.f1.b4.monthly")) and f("e.f1.minholm") > 0.05,
        "only weekly basket excludes zero before adjustment": lo("e.f1.b4.weekly") > 0 and all(
            inc0(k) for k in ("e.f1.cu.weekly", "e.f1.cu.monthly", "e.f1.b4.monthly")),
        "weekly basket fragile": inc0("e.wed.b4") and inc0("e.al.weekly"),
        "power is weak": f("e.mde.min") > 0.15,
        "F2 all six include zero": ((p[p.family == "F2"].lower < 0) & (p[p.family == "F2"].upper > 0)).all(),
        "gross broad-stock exposure of copper rose": lo("g.SPX.cu") > 0 and lo("g.NDX.cu") > 0,
        "gross chip exposure of copper unclear": inc0("g.SOX.cu"),
        "zinc's gross exposure to all three rose": all(lo(f"g.{k}.zn") > 0 for k in ("SPX", "NDX", "SOX")),
        "S&P rise for copper not robust to big days": inc0("g.SPX.cu.trim") and lo("g.SPX.cu.noapr") > 0,
        "Nasdaq-100 rise survives big days": lo("g.NDX.cu.trim") > 0,
        "Nasdaq-100 VIF above 10": f("e.vif.ndx") > 10,
        "two primary 'rise' readings": v["e.nrises"] == "2",
        "F3 weekly basket passes Holm but not BH": f("e.f3.holm") < 0.05 < f("e.f3.bh"),
        "F3 fragile on Wednesday, nickel": inc0("e.x2.wed") and inc0("e.x2.noni"),
        "next-session change positive for copper, not zinc": lo("e.x4.cu") > 0 and inc0("e.x4.zn"),
        "no long-run link": f("e.f4.semi") > 0.05 and f("e.f4.comp") > 0.05,
        "most random-walk pairs look as linked": f("e.spur.semi") > 50 and f("e.spur.comp") > 50,
        "no extension break": f("e.f4brk.minp") > 0.05,
        "zinc change survives cyclical funds": lo("e.f5") > 0 and f("e.f5.holm") < 0.05,
        "only aluminium suitable": v["e.suitable"] == "al",
        "zinc the only metal of six whose own change excludes zero": [
            m for m in ("cu", "al", "zn", "pb", "ni", "sn")
            if not (read("exploratory_baskets").set_index("test").loc[f"{m} alone", "lower"] < 0
                    < read("exploratory_baskets").set_index("test").loc[f"{m} alone", "upper"])] == ["zn"],
        "copper against aluminium unclear at every horizon": all(inc0(f"e.al.{f}") for f in ("daily", "weekly", "monthly")),
        "X7 zinc in dollars still rose": lo("z.znusd.full.ch") > 0,
        "X7 yuan change small": 0 < lo("z.fx.full.ch") and f("z.fx.full.ch") < 0.03,
        "X7 gaps barely follow yuan": all(abs(f(f"z.pt.{m}")) < 0.5 for m in ("zn", "cu", "al")),
        "X7 zinc unclear without crisis, all windows": all(inc0(f"z.zn.{s}.ch") for s in ("crisis", "crisis_pre", "crisis_core")),
        "X7 pre slope near zero without crisis": abs(f("z.zn.crisis.pre")) < 0.01,
        "X7 London zinc sign flip by year": (yr[yr.year <= 2022].estimate < 0).all() and (yr[yr.year >= 2023].estimate > 0).all(),
        "X7 energy prices do not explain": abs(f("z.zn.full.ch.energy") - f("z.zn.full.ch")) < 0.01,
        "X7 negative slope on ordinary days": hi("z.rg.other") < 0 and inc0("z.rg.infl"),
        "X7 June 2021 false break": hi("z.plac.jun2021") < 0,
        "X7 copper minus zinc still negative": f("z.cuzn.crisis.ch") < -0.05 and hi("z.lcuzn.crisis.ch") < 0,
        "timing: none of six significant": (main.holm > 0.05).all(),
        "timing: 30-min semi->copper estimate fell, includes zero": f("t.semi.030") < 0 and inc0("t.semi.030"),
        "timing: trimmed fall excludes zero, open-dropped does not": hi("t.semi.030.trim") < 0 and inc0("t.semi.030.open"),
        "clock: all three include zero, only overlap positive": all(inc0(f"t.clock.{w}") for w in ("gap", "remaining", "full", "rev"))
                                                               and f("t.clock.gap") > 0 > f("t.clock.remaining"),
        "London: LME post positive, change includes zero": lo("l.lme.post") > 0 and inc0("l.lme.ch") and inc0("l.diff.ch"),
        "London: Shanghai post includes zero": inc0("l.shfe.post"),
        "London: difference post excludes zero": lo("l.diff.post") > 0,
        "London: joint model post positive": lo("l.joint.post") > 0,
    }
    failed = [k for k, ok in c.items() if not ok]
    if failed:
        raise ValueError("Claims that no longer hold: " + "; ".join(failed))


def crosscheck(v: dict[str, str]) -> list[str]:
    """Numbers must read the same as in the report where each was first published."""
    texts, missing = {}, []
    for k, (repo, rel) in REPORTS.items():
        path = repo / rel
        if not path.exists():
            missing.append(k)
            continue
        texts[k] = (subprocess.run(["pdftotext", str(path), "-"], capture_output=True, text=True).stdout
                    if path.suffix == ".pdf" else path.read_text())
    uni = lambda s: s.replace("-", "−").replace("+", "")  # Codex writes −2.5 and 0.9 without a plus sign
    br = lambda k, scale=1.0: (f"{num(float(v[k]) * scale)} [{num(float(v[k + '.ci'].split(' to ')[0]) * scale)}, "
                               f"{num(float(v[k + '.ci'].split(' to ')[1]) * scale)}]").replace("-", "−")
    checks = {
        "original": [r"\newcommand{\studyMain}{" + v["o.main"] + "}", r"\newcommand{\studyZinc}{" + v["o.zn"] + "}",
                     r"\newcommand{\studyCopper}{" + v["o.cu"] + "}", r"\newcommand{\studyCper}{" + v["o.cper.key"] + "}"],
        "supplement": [v["e.f1.cu.weekly"].replace("-", "−"), v["e.f3"], v["z.zn.crisis.ch"], v["z.fx.full.ch"],
                       v["e.f5"], v["z.cuzn.crisis.ch"].replace("-", "−")],
        "transmission": [uni(v["t.semi.030"]), uni(v["t.semi.030.ci"].split(" to ")[0]), uni(v["t.cu.030"]),
                         uni(v["t.clock.gap"]), uni(v["t.clock.remaining"]), uni(v["t.clock.rev"]), v["t.rows"]],
        "synthesis": [br("o.main"), br("o.cu"), br("o.al"), br("o.b4"), br("o.cper.key"), br("z.zn.crisis.ch"),
                      br("z.cuzn.crisis.ch"), br("z.lcuzn.crisis.ch"), br("t.semi.030", 0.01), br("t.cu.030", 0.01),
                      br("l.diff.ch", 0.01), f"{v['g.SPX.cu.pre'][1:]} to {v['g.SPX.cu.post'][1:]}", v["o.n"], v["z.n"],
                      v["t.rows"], v["t.days"], v["l.n"], v["t.clock.n"], v["o.tonnes"], f"{v['o.znshare']}%",
                      f"p = {v['l.diff.post.p']}", f"p = {v['l.diff.ch.p']}"],
        "london": [uni(v["l.lme.post"]), uni(v["l.lme.ch"]), uni(v["l.diff.ch"]), v["l.diff.ch.p"], uni(v["l.joint.post"]), v["l.n"]],
    }
    bad = [f"{k}: {s!r}" for k, items in checks.items() if k in texts for s in items if s not in texts[k]]
    if bad:
        raise ValueError("Numbers that read differently from their source report: " + "; ".join(bad))
    return [f"cross-check skipped for {k}: report not on this machine" for k in missing]


# ---------- figures ----------

def _fig(w, h, **grid):
    fig = Figure(figsize=(w, h), facecolor="white", layout="constrained")
    FigureCanvasAgg(fig)
    axes = np.atleast_1d(fig.subplots(**grid))
    for ax in axes.flat:
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_axisbelow(True)
    return fig, axes


def _save(fig, name):
    FIGS.mkdir(exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(FIGS / f"{name}.{ext}", dpi=200, metadata={"CreationDate": None} if ext == "pdf" else None)


def _forest(ax, rows, colours):
    """rows: (label, estimate, lower, upper); drawn top to bottom."""
    y = np.arange(len(rows))
    for i, (label, e, lo, hi) in enumerate(rows):
        ax.hlines(i, lo, hi, color=colours[i], linewidth=1.5)
        ax.plot(e, i, "o", color=colours[i], markersize=5, markeredgecolor="white", markeredgewidth=0.6)
    ax.set_yticks(y, [r[0] for r in rows])
    ax.tick_params(axis="y", length=0, labelcolor=INK)
    ax.set_ylim(len(rows) - 0.5, -0.5)
    ax.grid(axis="x", color=GRID, linewidth=0.5)
    ax.axvline(0, color=GREY, linewidth=0.8)


def figures() -> None:
    rb, bk = read("robustness").set_index("check"), read("exploratory_baskets").set_index("test")
    m = read("main_regression").set_index("term").loc["semi_x_post"]
    cp = read("exploratory_cper").set_index("test").loc["key"]
    p = read("ext_primary_all")
    f1 = p[p.family == "F1"].set_index(["dependent", "freq"])
    e = lambda r: (r["estimate"], r["lower"], r["upper"])
    rows = [("Copper − zinc, daily (planned test)", m["coef"], m["lower"], m["upper"]),
            ("Copper alone, daily", *e(rb.loc["copper_alone"])),
            ("Copper − aluminium, daily", *e(rb.loc["aluminium_base"])),
            ("Copper − four other metals, daily", *e(bk.loc["cu - basket4 (no zn)"])),
            ("US copper fund (CPER), daily", *e(cp)),
            ("Copper alone, weekly", *e(f1.loc[("cu", "weekly")])),
            ("Copper alone, monthly", *e(f1.loc[("cu", "monthly")])),
            ("Copper − four metals, weekly", *e(f1.loc[("cu - basket4", "weekly")])),
            ("Copper − four metals, monthly", *e(f1.loc[("cu - basket4", "monthly")])),
            ("Zinc alone, daily", *e(bk.loc["zn alone"]))]
    with mpl.rc_context(STYLE):
        fig, (ax,) = _fig(6.6, 2.35)
        _forest(ax, rows, [GREY] + [BLUE] * 8 + [ORANGE])
        ax.axvline(0.05, color=GREY, linewidth=0.8, linestyle=(0, (4, 3)))
        ax.annotate("meaningful rise (0.05)", xy=(0.05, 1), xycoords=("data", "axes fraction"), xytext=(3, -2),
                    textcoords="offset points", fontsize=7, color=GREY, va="top")
        ax.set_xlabel("Change after 30 Nov 2022 (pct. points per 1% chip-stock move), 95% interval")
        _save(fig, "fig1_chip_sensitivity")

    x = read("ext_x1_gross").set_index(["check", "factor", "dependent"])
    with mpl.rc_context(STYLE):
        fig, (ax,) = _fig(6.6, 1.75)
        labels = {"SPX": "S&P 500 (all large US firms)", "NDX": "Nasdaq-100 (large tech-heavy firms)", "SOX": "Semiconductor index"}
        for dep, name, colour, marker, off in (("cu", "Copper", BLUE, "o", -0.14), ("zn", "Zinc", ORANGE, "D", 0.14)):
            for i, fac in enumerate(labels):
                r = x.loc[("full sample", fac, dep)]
                ax.hlines(i + off, r.lower, r.upper, color=colour, linewidth=1.5)
                ax.plot(r.estimate, i + off, marker, color=colour, markersize=5, markeredgecolor="white",
                        label=name if i == 0 else None)
        ax.set_yticks(range(3), list(labels.values()))
        ax.tick_params(axis="y", length=0, labelcolor=INK)
        ax.set_ylim(2.5, -0.5)
        ax.grid(axis="x", color=GRID, linewidth=0.5)
        ax.axvline(0, color=GREY, linewidth=0.8)
        ax.set_xlabel("Change after 30 Nov 2022 (pct. points per 1% index move), 95% interval")
        ax.legend(loc="lower right", frameon=False)
        _save(fig, "fig2_broad_vs_chips")

    yr = read("ext_x7_yearly")
    with mpl.rc_context(STYLE):
        fig, (ax,) = _fig(6.6, 2.0)
        ax.axvspan(2021 + 8 / 12 - 0.5, 2022.5, color="#f3e3d6", zorder=0)
        ax.annotate("Energy crisis\nSep 2021 to\nDec 2022", xy=(2021.83, 0.30), fontsize=6.5, color=GREY, ha="center", va="top")
        for dep, name, colour, marker, off in (("lme_zn", "London zinc", ORANGE, "D", -0.12), ("lme_cu", "London copper", BLUE, "o", 0.12)):
            g = yr[yr.dependent == dep]
            ax.errorbar(g.year + off, g.estimate, yerr=[g.estimate - g.lower, g.upper - g.estimate], fmt=marker, color=colour,
                        markersize=4.5, elinewidth=1.1, markeredgecolor="white", markeredgewidth=0.5, label=name)
        ax.axhline(0, color=GREY, linewidth=0.8)
        ax.axvline(2021.5 + 11 / 12, color=GREY, linewidth=0.9, linestyle=(0, (5, 3)))
        ax.annotate("ChatGPT", xy=(2022.47, -0.36), fontsize=7, color=GREY)
        ax.set_xticks(range(2018, 2027))
        ax.set_ylabel("Response to 1% chip\nmove (pct. points)")
        ax.set_xlabel("Calendar year (95% intervals)")
        ax.grid(axis="y", color=GRID, linewidth=0.5)
        ax.legend(loc="lower left", bbox_to_anchor=(0.6, 0.0), frameon=False, ncols=2)
        _save(fig, "fig3_zinc_by_year")

    # Appendix: intraday timing and London daily quotes (Codex), and the zinc parts
    t = read("timing_results")
    main = t[(t.check == "main") & (t.status == "primary")]
    names = {"0-5": "first 5 min", "0-30": "next 30 min", "front": "speed"}
    rows, cols = [], []
    for src, label, colour in (("cu", "Cu → chips", BLUE), ("semi", "Chips → Cu", ORANGE)):
        for w in ("0-5", "0-30", "front"):
            r = main[(main.source == src) & (main.window == w)].iloc[0]
            rows.append((f"{label}: {names[w]}", 100 * r.change, 100 * r.change_lo, 100 * r.change_hi))
            cols.append(colour)
    lt = read("london_timing").set_index(["window", "metal"])
    lrows = []
    for metal, label in (("lme", "London 3-month"), ("shfe", "Shanghai"), ("lme_minus_shfe", "London − Shanghai")):
        r = lt.loc[("remaining", metal)]
        lrows.append((label, 100 * r.change, 100 * r.change_lo, 100 * r.change_hi))
    with mpl.rc_context(STYLE):
        fig, (a, b) = _fig(6.6, 2.2, ncols=2)
        _forest(a, rows, cols)
        a.set_title("Five-minute data (Shanghai night)", loc="left")
        a.set_xlabel("Change after break (bp per 1%)")
        _forest(b, lrows, [ORANGE, BLUE, GREY])
        b.set_title("Daily quotes only", loc="left")
        b.set_xlabel("Change after break (bp per 1%)")
        _save(fig, "figA_timing_london")

    x7 = read("ext_x7_parts").query("model == 'as planned' and quantity == 'gamma'").set_index(["sample", "dependent"])
    parts = {"zn_ret": "Shanghai zinc (yuan)", "yuan": "Yuan per dollar", "lme_zn": "London zinc (dollars)",
             "zn_prem": "Shanghai premium over London"}
    with mpl.rc_context(STYLE):
        fig, (ax,) = _fig(6.4, 2.1)
        for sample, name, colour, marker, off in (("full", "All days", BLUE, "o", -0.14),
                                                  ("crisis", "Energy crisis left out", ORANGE, "D", 0.14)):
            for i, dep in enumerate(parts):
                r = x7.loc[(sample, dep)]
                ax.hlines(i + off, r.lower, r.upper, color=colour, linewidth=1.5)
                ax.plot(r.estimate, i + off, marker, color=colour, markersize=5, markeredgecolor="white", label=name if i == 0 else None)
        ax.set_yticks(range(len(parts)), list(parts.values()))
        ax.tick_params(axis="y", length=0, labelcolor=INK)
        ax.set_ylim(len(parts) - 0.5, -0.5)
        ax.grid(axis="x", color=GRID, linewidth=0.5)
        ax.axvline(0, color=GREY, linewidth=0.8)
        ax.set_xlabel("Change after 30 Nov 2022 (pct. points per 1% chip move), 95% interval")
        ax.legend(loc="lower right", frameon=False)
        _save(fig, "figA_zinc_parts")
    for name in ("rolling_sensitivity", "copper_gold_correlation"):
        shutil.copyfile(DATA / f"{name}.pdf", FIGS / f"{name}.pdf")


# ---------- generated table rows ----------

def _m(s: str) -> str:
    return f"${s}$"


def tables() -> None:
    out = HERE / "tables"
    out.mkdir(exist_ok=True)
    names = {"const": "Constant", "semi_ret": "Semiconductors", "semi_x_post": "Semiconductors $\\times$ Post ($\\gamma$)",
             "post": "Post", "spx_ret": "S\\&P 500", "csi_ret": "CSI 300", "usd_ret": "US dollar index",
             "d_ust10": "10-year Treasury yield change", "spx_ret_x_post": "S\\&P 500 $\\times$ Post",
             "csi_ret_x_post": "CSI 300 $\\times$ Post", "usd_ret_x_post": "Dollar $\\times$ Post",
             "d_ust10_x_post": "Yield change $\\times$ Post"}
    m = read("main_regression")
    (out / "main.tex").write_text("".join(
        f"{names[r.term]} & {_m(num(r.coef, 4))} & {r.se:.4f} & {_m(num(r.lower, 4))} to {_m(num(r.upper, 4))}\\\\\n"
        for r in m.itertuples()))
    tests = {"gamma_SOX": "Semiconductor slope", "N1 gamma_NDX": "Nasdaq-100 instead", "N2 gamma_SOX": "Both: semiconductors",
             "N2 gamma_NDX": "Both: Nasdaq-100", "cumulative change, lags 0-5": "Delays, 0--5 days",
             "cumulative change, lags 0-4": "Delays, 0--4 weeks", "Engle-Granger ct, copper on SOX": "Long run, semiconductors",
             "Engle-Granger ct, copper on Nasdaq Composite": "Long run, Nasdaq Composite",
             "xli replaces semi": "Zinc on industrials", "pave replaces semi": "Zinc on infrastructure",
             "xlb replaces semi": "Zinc on materials", "semi with xli, pave, xlb added": "Zinc on chips, funds added",
             "china infrastructure added": "Zinc, China infrastructure added"}
    deps = {"cu": "Copper", "cu - basket4": "Cu $-$ 4 metals", "zn": "Zinc"}
    lines, fam = [], None
    for r in read("ext_primary_all").itertuples():
        if fam not in (None, r.family):
            lines.append("\\addlinespace\n")
        fam = r.family
        est = f"$t={r.statistic:.2f}$" if r.family == "F4" else _m(num(r.estimate))
        ci = "" if r.family == "F4" else f"{_m(num(r.lower))} to {_m(num(r.upper))}"
        lines.append(f"{r.family} & {tests[r.test]} & {deps[r.dependent]} & {r.freq} & {est} & {ci} & {r.p:.3f} & {r.p_holm:.3f}\\\\\n")
    (out / "primary.tex").write_text("".join(lines))
    t = read("timing_results")
    main = t[(t.check == "main") & (t.status == "primary")]
    w = {"0-5": "First 5 minutes", "0-30": "Next 30 minutes", "front": "Speed (early vs later)"}
    rows = []
    for src, lab in (("cu", "Copper $\\to$ chips"), ("semi", "Chips $\\to$ copper")):
        for k in ("0-5", "0-30", "front"):
            r = main[(main.source == src) & (main.window == k)].iloc[0]
            rows.append(f"{lab} & {w[k]} & {_m(num(100 * r.pre, 1))} & {_m(num(100 * r.post, 1))} & {_m(num(100 * r.change, 1))} & "
                        f"{_m(num(100 * r.change_lo, 1))} to {_m(num(100 * r.change_hi, 1))} & {r.holm:.2f}\\\\\n")
    (out / "timing.tex").write_text("".join(rows))
    lt = read("london_timing").set_index(["window", "metal"])
    rows = []
    for metal, lab in (("lme", "London three-month"), ("cash", "London cash"), ("shfe", "Shanghai futures"),
                       ("lme_minus_shfe", "London minus Shanghai")):
        r = lt.loc[("remaining", metal)]
        rows.append(f"{lab} & {_m(num(100 * r.pre, 1))} & {_m(num(100 * r.post, 1))} ({_m(num(100 * r.post_lo, 1))} to "
                    f"{_m(num(100 * r.post_hi, 1))}) & {_m(num(100 * r.change, 1))} ({_m(num(100 * r.change_lo, 1))} to "
                    f"{_m(num(100 * r.change_hi, 1))}) & {r.change_p:.3f}\\\\\n")
    (out / "london.tex").write_text("".join(rows))


# ---------- build ----------

def build(v: dict[str, str]) -> None:
    body = "".join(rf"\expandafter\def\csname fp@{k}\endcsname{{{s}}}" + "\n" for k, s in sorted(v.items()))
    (HERE / "values.tex").write_text("% Generated by build.py from data/. Do not edit by hand.\n" + body)
    tex = (HERE / "final_paper.tex").read_text()
    used = set(re.findall(r"\\(?:V|T|CI|E)\{([^}]+)\}", tex))
    unknown = sorted(k for k in used if not k.startswith("#") and k not in v and k.removesuffix(".ci") not in v)
    if unknown:
        raise ValueError("Keys used in the paper but not computed: " + ", ".join(unknown))
    with tempfile.TemporaryDirectory() as tmp:
        for _ in range(2):
            done = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f"-output-directory={tmp}",
                                   "final_paper.tex"], cwd=HERE, capture_output=True, text=True, errors="replace")
            if done.returncode:
                raise RuntimeError(done.stdout[-2000:])
        log = (Path(tmp) / "final_paper.log").read_text(errors="replace")
        for bad in ("Overfull \\hbox", "LaTeX Warning: Reference", "LaTeX Warning: There were undefined"):
            if bad in log:
                raise ValueError(f"{bad} in the LaTeX log:\n" + log[log.index(bad):][:400])
        shutil.copyfile(Path(tmp) / "final_paper.pdf", HERE / "final_paper.pdf")
        # The brief is the paper's first two pages.
        pages = [str(Path(tmp) / f"page{i}.pdf") for i in (1, 2)]
        subprocess.run(["pdfseparate", "-f", "1", "-l", "2", str(HERE / "final_paper.pdf"), str(Path(tmp) / "page%d.pdf")], check=True)
        subprocess.run(["pdfunite", *pages, str(HERE / "brief.pdf")], check=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true", help="copy the tables again from outputs/ first")
    args = ap.parse_args()
    if args.refresh:
        refresh()
    notes = verify_copies()
    v = values()
    claims(v)
    notes += crosscheck(v)
    figures()
    tables()
    build(v)
    print(f"built final_paper.pdf and brief.pdf from {len(v)} values")
    for n in notes:
        print("note:", n)


if __name__ == "__main__":
    sys.exit(main())
