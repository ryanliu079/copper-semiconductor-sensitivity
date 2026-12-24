"""Descriptive change estimates for two directions. Time axis is response horizon."""

import matplotlib as mpl
from matplotlib.figure import Figure
import numpy as np
from copper_ai.paths import FIGURES


def plot(results):
    with mpl.rc_context(
        {
            "svg.hashsalt": "transmission",
            "font.family": "DejaVu Sans",
            "text.color": "#17334a",
            "axes.labelcolor": "#17334a",
            "xtick.color": "#17334a",
            "ytick.color": "#17334a",
        }
    ):
        fig = Figure(figsize=(10.8, 5.3), facecolor="#faf9f5")
        fig.subplots_adjust(left=0.10, right=0.97, top=0.72, bottom=0.26, wspace=0.32)
        fig.text(
            0.055,
            0.89,
            "Did either market start leading the other?",
            size=21,
            weight="bold",
        )
        fig.text(
            0.055,
            0.81,
            "Change in cumulative response after 30 November 2022   •   Basis points per 1% move in the first market",
            size=11,
        )
        for ax, src, label, color in zip(
            fig.subplots(1, 2),
            ["cu", "semi"],
            ["Shanghai copper  →  SMH", "SMH  →  Shanghai copper"],
            ["#ad552c", "#00766d"],
        ):
            d = (
                results.query("check=='main' and source==@src")
                .set_index("window")
                .loc[["0-5", "0-15", "0-30"]]
            )
            x = np.arange(3)
            ax.set_facecolor("none")
            ax.set_title(
                label, fontsize=13, loc="left", weight="bold", color=color, pad=12
            )
            ax.axhline(0, color="#516574", lw=1)
            ax.errorbar(
                x,
                d.change * 100,
                yerr=(d.change_hi - d.change) * 100,
                fmt="o",
                color=color,
                ms=8,
                lw=2,
                capsize=6,
            )
            ax.set_xticks(x, ["5 min", "15 min", "30 min"])
            ax.set_xlim(-0.5, 2.5)
            ax.margins(y=0.14)
            ax.grid(axis="y", alpha=0.22)
            ax.spines[:].set_visible(False)
            ax.tick_params(length=0, pad=6)
        fig.text(
            0.055,
            0.116,
            "Bars show unadjusted 95% intervals. Each includes zero. The two panels use different vertical scales.",
            fontsize=10,
        )
        fig.text(
            0.055,
            0.058,
            "SHFE copper futures and US semiconductor ETF (SMH)   •   09:40–11:30 ET signals   •   2018–June 2025   •   15 min is secondary",
            fontsize=9,
            color="#466171",
        )
        for ext in ("png", "svg"):
            fig.savefig(
                FIGURES / f"timing_response.{ext}",
                dpi=180,
                metadata={"Date": None} if ext == "svg" else {},
            )
