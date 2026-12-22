"""All data here is synthetic and seeded. Images go to tmp_path only."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest

from copper_ai import plots


@pytest.fixture
def returns():
    rng = np.random.default_rng(0)
    dates = pd.bdate_range("2017-12-01", "2026-12-18")
    common = rng.normal(0, 0.006, len(dates))
    cu = pd.Series(common + rng.normal(0, 0.01, len(dates)), dates)
    au = pd.Series(common + rng.normal(0, 0.007, len(dates)), dates)
    return cu, au


@pytest.fixture
def sensitivity():
    rng = np.random.default_rng(1)
    dates = pd.bdate_range("2019-01-15", "2026-12-18")
    coef = pd.Series(0.03 + rng.normal(0, 0.004, len(dates)).cumsum() / 4, dates)
    return pd.DataFrame({"coef": coef, "lower": coef - 0.05, "upper": coef + 0.05})


@pytest.fixture
def drawn(monkeypatch):
    """Capture axis contents just before saving, since the figure is cleared afterwards."""
    seen = {}
    original = plots._finish

    def spy(fig, ax, out_dir, name):
        clear, fig.clear = fig.clear, lambda: None
        path = original(fig, ax, out_dir, name)
        seen.update(
            xlabel=ax.get_xlabel(),
            ylabel=ax.get_ylabel(),
            texts=[t.get_text() for t in ax.texts],
            legend=[t.get_text() for t in ax.get_legend().get_texts()],
            lines={ln.get_label(): ln.get_xydata() for ln in ax.lines},
            vertical=[ln.get_xdata()[0] for ln in ax.lines if list(ln.get_ydata()) == [0, 1]],
            zero=any(list(ln.get_ydata()) == [0, 0] for ln in ax.lines),
        )
        clear()
        return path

    monkeypatch.setattr(plots, "_finish", spy)
    return seen


def check_files(path, folder):
    assert path.parent == folder
    assert path.read_bytes().startswith(b"\x89PNG")
    assert "<svg" in path.with_suffix(".svg").read_text()
    assert plt.get_fignums() == []


def check_marks(drawn):
    assert drawn["texts"] == ["ChatGPT launch"]
    assert pd.Timestamp(drawn["vertical"][0]) == pd.Timestamp("2022-11-30")
    assert drawn["zero"]
    assert "year" in drawn["xlabel"]


def test_rolling_correlation_matches_numpy_and_uses_full_windows(returns):
    cu, au = returns
    corr = plots.rolling_correlation(cu, au, 60)
    assert corr.notna().all()
    assert len(corr) == len(cu) - 59
    assert corr.index[0] == cu.index[59]
    assert corr.iloc[0] == pytest.approx(np.corrcoef(cu[:60], au[:60])[0, 1])
    assert corr.iloc[-1] == pytest.approx(np.corrcoef(cu[-60:], au[-60:])[0, 1])


def test_rolling_correlation_counts_only_common_sessions(returns):
    cu, au = (s.iloc[:10].copy() for s in returns)
    cu.iloc[2] = np.nan
    corr = plots.rolling_correlation(cu, au.drop(au.index[5]), 4)
    assert len(corr) == 8 - 3
    assert corr.index[0] == cu.index[4]  # sessions 0, 1, 3, 4


def test_rolling_correlation_too_short_is_empty(returns):
    cu, au = returns
    assert plots.rolling_correlation(cu[:59], au[:59], 60).empty


def test_correlation_chart(returns, drawn, tmp_path):
    path = plots.plot_copper_gold_correlation(*returns, out_dir=tmp_path / "figs")
    check_files(path, tmp_path / "figs")
    check_marks(drawn)
    assert drawn["legend"] == ["60 sessions", "252 sessions"]
    assert "no units" in drawn["ylabel"]
    # December 2017 is excluded: the 60-session line starts on the 60th session of 2018.
    first = plots.mpl.dates.num2date(drawn["lines"]["60 sessions"][0, 0]).date()
    assert first == pd.bdate_range("2018-01-01", periods=60)[-1].date()


def test_correlation_chart_rejects_short_sample(returns, tmp_path):
    cu, au = returns
    with pytest.raises(ValueError, match="252"):
        plots.plot_copper_gold_correlation(cu[:200], au[:200], out_dir=tmp_path)


def test_sensitivity_chart(sensitivity, drawn, tmp_path):
    path = plots.plot_rolling_sensitivity(sensitivity, out_dir=tmp_path)
    check_files(path, tmp_path)
    check_marks(drawn)
    assert set(drawn["legend"]) == {"Coefficient", "95% confidence band"}
    assert "pct. points" in drawn["ylabel"]


def test_sensitivity_chart_rejects_bad_input(sensitivity, tmp_path):
    with pytest.raises(ValueError, match="upper"):
        plots.plot_rolling_sensitivity(sensitivity.drop(columns="upper"), out_dir=tmp_path)
    swapped = sensitivity.rename(columns={"lower": "upper", "upper": "lower"})
    with pytest.raises(ValueError, match="between"):
        plots.plot_rolling_sensitivity(swapped, out_dir=tmp_path)


def test_gamma_comparison_writes_files(tmp_path):
    from copper_ai.plots import GAMMA_LABELS, plot_gamma_comparison

    df = pd.DataFrame({"estimate": 0.0, "lower": -0.1, "upper": 0.1}, index=list(GAMMA_LABELS))
    png = plot_gamma_comparison(df, 0.05, out_dir=tmp_path)
    assert png.exists() and png.with_suffix(".pdf").exists()
    with pytest.raises(KeyError):
        plot_gamma_comparison(df.drop(index="main"), 0.05, out_dir=tmp_path)
