"""Collect the primary tests, adjust for multiple testing and apply the spec's verdict rule."""
import json

import pandas as pd

from copper_ai.ext_stats import bh, holm, reading
from copper_ai.model import COMPARABLE
from copper_ai.paths import TABLES

COUNTS = {"F1": 4, "F2": 6, "F3": 4, "F4": 2, "F5": 5}


def collect(tables=TABLES) -> pd.DataFrame:
    out = pd.concat([pd.read_csv(tables / f"ext_{f.lower()}_primary.csv") for f in COUNTS], ignore_index=True)
    found = out["family"].value_counts().to_dict()
    if found != COUNTS:
        raise ValueError(f"primary tests do not match the spec: {found}")
    out["p_holm"] = out.groupby("family")["p"].transform(lambda p: holm(p.to_numpy()))
    out["p_bh"] = bh(out["p"].to_numpy())
    slopes = out["family"] != "F4"
    out.loc[slopes, "reading"] = [reading(r.estimate, r.upper, r.p_holm) for r in out[slopes].itertuples()]
    return out


def overall(primary: pd.DataFrame, placebos: pd.DataFrame) -> dict:
    """Verdict on longer horizons, from F1 and its placebos only (spec, Overall verdict)."""
    f1 = primary[primary["family"] == "F1"]
    supported, flagged = [], []
    for r in f1[f1["reading"] == "rise"].itertuples():
        same = placebos[(placebos["dependent"] == r.dependent) & (placebos["freq"] == r.freq)]
        comparable = (same["estimate"] >= COMPARABLE * r.estimate).any()
        (flagged if comparable else supported).append(f"{r.dependent}, {r.freq}")
    if supported:
        verdict = "supported"
    elif (f1["reading"] == "meaningful rise challenged").all():
        verdict = "challenged"
    else:
        verdict = "left open"
    return {"verdict": verdict, "rises": supported, "rises_with_comparable_placebo": flagged,
            "smallest_mde80": round(float(f1["mde80"].min()), 3), "largest_mde80": round(float(f1["mde80"].max()), 3)}


def run() -> tuple[pd.DataFrame, dict]:
    primary = collect()
    primary.to_csv(TABLES / "ext_primary_all.csv", index=False)
    verdict = overall(primary, pd.read_csv(TABLES / "ext_f1_placebos.csv"))
    (TABLES / "ext_verdict.json").write_text(json.dumps(verdict, indent=2) + "\n")
    return primary, verdict
