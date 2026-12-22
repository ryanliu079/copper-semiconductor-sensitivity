import datetime as dt
import io
import zipfile

import pandas as pd
import pytest

from copper_ai import download, panel, snapshot


@pytest.mark.parametrize("day", ["2022-11-10", "2026-11-12", "2023-11-10"])
def test_adjacent_thursday_or_friday_is_not_a_joint_closure(day):
    data = pd.DataFrame(1., index=pd.bdate_range(end=pd.Timestamp(day) + pd.offsets.BDay(2), periods=5), columns=["spx", "semi", "smh", "usd", "ust10"])
    data.loc[day, ["usd", "ust10"]] = float("nan")
    with pytest.raises(ValueError, match="ordinary days"):
        panel.check_us_levels(data)


def test_unfinished_refresh_is_logged_but_not_selected(tmp_path, monkeypatch):
    monkeypatch.setattr(download, "DATA_RAW", tmp_path)
    monkeypatch.setattr(panel, "DATA_RAW", tmp_path)
    name = "fred_SP500_2026-12-22.csv"
    old = tmp_path / "fred_SP500_2026-12-21.csv"
    old.touch()
    body = b"observation_date,SP500\n2018-01-02,2695.81\n"
    path = download._save(name, body, "https://example.org")
    assert path.read_bytes() == body
    assert "1 | 2018-01-02 | 2018-01-02 | 0" in (tmp_path / "MANIFEST.md").read_text()
    assert panel._newest("fred_SP500_*.csv") == old
    with pytest.raises(FileExistsError):
        download._save(name, body, "https://example.org")
    (path.parent / "COMPLETE").touch()
    assert panel._newest("fred_SP500_*.csv") == path
    with pytest.raises(FileNotFoundError):
        panel._newest("fred_DGS10_*.csv")
    assert snapshot.latest(tmp_path) == path.parent


def test_workbook_manifest_counts_contract_days(tmp_path):
    folder = tmp_path / "2026-12-22"
    folder.mkdir()
    path = folder / "shfe_futures_2025_2026-12-22.zip"
    buf = io.BytesIO()
    pd.DataFrame({"合约": ["CU2503", None, "pb2503"], "日期": [20250102, 20250103, 20250102],
                  "收盘价": [100, 102, 200]}).to_excel(buf, index=False)
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("prices.xlsx", buf.getvalue())
    snapshot.record(tmp_path, path, "https://example.org")
    assert "2 | 2025-01-02 | 2025-01-03 | 0" in (tmp_path / "MANIFEST.md").read_text()


def test_failure_after_fred_leaves_previous_snapshot_active(tmp_path, monkeypatch):
    monkeypatch.setattr(download, "DATA_RAW", tmp_path)
    monkeypatch.setattr(download, "_today", lambda: "2026-12-22")
    monkeypatch.setattr(download, "_get", fake_fred)
    def fail(tickers):
        raise ConnectionError("interrupted")
    monkeypatch.setattr(download, "download_etfs", fail)
    with pytest.raises(ConnectionError):
        download.download_all()
    assert snapshot.latest(tmp_path) == tmp_path
    assert len((tmp_path / "MANIFEST.md").read_text().splitlines()) == 4


def test_retry_on_the_same_day_keeps_saved_files_and_logs_each_once(tmp_path, monkeypatch):
    monkeypatch.setattr(download, "DATA_RAW", tmp_path)
    monkeypatch.setattr(download, "_today", lambda: "2026-12-22")
    calls = []

    def get(url):
        calls.append(url)
        if len(calls) == 3:
            raise ConnectionError("interrupted")
        return fake_fred(url)

    monkeypatch.setattr(download, "_get", get)
    monkeypatch.setattr(download, "download_etfs", lambda tickers: [])
    monkeypatch.setattr(download, "download_csi300", lambda: [])
    monkeypatch.setattr(download, "download_shfe_years", lambda: [])
    monkeypatch.setattr(download, "download_shfe_daily", lambda start, end: [])
    monkeypatch.setattr(download, "_check_shfe", lambda folder, end: None)
    monkeypatch.setattr(download, "_check_series", lambda folder: None)
    with pytest.raises(ConnectionError):
        download.download_all()
    assert snapshot.latest(tmp_path) == tmp_path
    download.download_all()
    assert len(calls) == 5  # two saved, one failed, then only the two still missing
    assert len((tmp_path / "MANIFEST.md").read_text().splitlines()) == 4
    assert snapshot.latest(tmp_path) == tmp_path / "2026-12-22"
    download.download_all()  # nothing left to do, and no error
    assert len(calls) == 5


def test_file_saved_but_not_logged_is_logged_on_retry(tmp_path, monkeypatch):
    monkeypatch.setattr(download, "DATA_RAW", tmp_path)
    name = "fred_SP500_2026-12-22.csv"
    (tmp_path / "2026-12-22").mkdir()
    (tmp_path / "2026-12-22" / name).write_text("observation_date,SP500\n2026-12-18,1\n")
    assert download._have(name, "u") and download._have(name, "u")
    assert (tmp_path / "MANIFEST.md").read_text().count(name) == 1


@pytest.mark.parametrize("body", [b"", b"observation_date,SP500\n"])
def test_unreadable_file_is_not_saved(tmp_path, monkeypatch, body):
    monkeypatch.setattr(download, "DATA_RAW", tmp_path)
    with pytest.raises(ValueError):
        download._save("fred_SP500_2026-12-22.csv", body, "u")
    assert list((tmp_path / "2026-12-22").iterdir()) == []


def fake_fred(url):
    code = url.split("id=")[1].split("&")[0]
    return f"observation_date,{code}\n2026-12-18,1\n".encode()


def test_missing_current_year_or_product_blocks_completion(tmp_path, monkeypatch):
    days = pd.to_datetime(["2025-12-31", "2026-01-05", "2026-12-21"])
    pd.DataFrame({"date": days}).to_csv(tmp_path / "sina_sh000300_test.csv", index=False)
    for year in range(2017, 2026):
        (tmp_path / f"shfe_futures_{year}_x.zip").touch()
    (tmp_path / "shfe_daily_20261221_x.json").touch()
    frame = pd.DataFrame([(d, m + "2701") for m in download.clean.PRODUCTS for d in days],
                         columns=["date", "contract"])
    monkeypatch.setattr(download.clean, "load_shfe", lambda folder: frame[frame.date != days[1]])
    with pytest.raises(ValueError, match="20260105"):
        download._check_shfe(tmp_path, days[-1].date())
    monkeypatch.setattr(download.clean, "load_shfe", lambda folder: frame.iloc[:-1])
    with pytest.raises(ValueError, match="au missing"):
        download._check_shfe(tmp_path, days[-1].date())
    monkeypatch.setattr(download.clean, "load_shfe", lambda folder: frame)
    download._check_shfe(tmp_path, days[-1].date())


def test_no_adjusted_column_is_rejected_before_save(tmp_path, monkeypatch):
    monkeypatch.setattr(download, "DATA_RAW", tmp_path)
    with pytest.raises(ValueError, match="Adj Close"):
        download._save("yahoo_CPER_2026-12-22.csv", b"Date,Close\n2026-12-18,12\n", "url")
    assert not list(tmp_path.rglob("*.csv"))


def test_only_unmatched_final_quote_can_be_blank(tmp_path):
    folder = tmp_path / "2026-12-22"
    folder.mkdir()
    for code in download.FRED_SERIES:
        (folder / f"fred_{code}_{folder.name}.csv").write_bytes(fake_fred(f"id={code}"))
    (folder / f"sina_sh000300_{folder.name}.csv").write_text("date,close\n2026-12-18,12\n")
    for ticker in download.ETFS:
        (folder / f"yahoo_{ticker}_{folder.name}.csv").write_text(
            "Date,Close,Adj Close,Volume,Dividends,Stock Splits\n"
            "2026-12-18,12,12,100,0,0\n2026-12-21,,,100,0,0\n")
    download._check_series(folder)
    for code in ("SP500", "NASDAQSOX"):
        with (folder / f"fred_{code}_{folder.name}.csv").open("a") as f:
            f.write("2026-12-21,12\n")
    with pytest.raises(ValueError, match="missing a close"):
        download._check_series(folder)


def test_pinned_snapshot_never_falls_back(tmp_path, monkeypatch):
    latest = tmp_path / "2026-12-23"
    latest.mkdir()
    (latest / "COMPLETE").touch()
    monkeypatch.setenv("COPPER_AI_SNAPSHOT", "original")
    assert snapshot.latest(tmp_path) == tmp_path
    monkeypatch.setenv("COPPER_AI_SNAPSHOT", "2026-12-22")
    with pytest.raises(FileNotFoundError):
        snapshot.latest(tmp_path)
    monkeypatch.setenv("COPPER_AI_SNAPSHOT", latest.name)
    assert snapshot.latest(tmp_path) == latest
