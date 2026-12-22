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
    monkeypatch.setattr(download, "_get", lambda url: b"observation_date,X\n2026-12-18,1\n")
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
        return b"observation_date,X\n2026-12-18,1\n"

    monkeypatch.setattr(download, "_get", get)
    monkeypatch.setattr(download, "download_etfs", lambda tickers: [])
    monkeypatch.setattr(download, "download_csi300", lambda: [])
    monkeypatch.setattr(download, "download_shfe_years", lambda: [])
    monkeypatch.setattr(download, "download_shfe_daily", lambda start, end: [])
    monkeypatch.setattr(download, "_check_shfe", lambda folder, start, end: None)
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
    (tmp_path / "2026-12-22" / name).write_text("observation_date,X\n2026-12-18,1\n")
    assert download._have(name, "u") and download._have(name, "u")
    assert (tmp_path / "MANIFEST.md").read_text().count(name) == 1


@pytest.mark.parametrize("body", [b"", b"observation_date,X\n"])
def test_unreadable_file_is_not_saved(tmp_path, monkeypatch, body):
    monkeypatch.setattr(download, "DATA_RAW", tmp_path)
    with pytest.raises(ValueError):
        download._save("fred_SP500_2026-12-22.csv", body, "u")
    assert list((tmp_path / "2026-12-22").iterdir()) == []


def test_missing_shfe_day_or_year_blocks_completion(tmp_path):
    (tmp_path / "sina_sh000300_2019-01-10.csv").write_text("date,close\n2019-01-08,1\n2019-01-09,1\n2019-01-10,1\n")
    for name in ("shfe_futures_2017_x.zip", "shfe_futures_2018_x.zip", "shfe_daily_20190108_x.json"):
        (tmp_path / name).touch()
    start = dt.date(2019, 1, 8)
    download._check_shfe(tmp_path, start, dt.date(2019, 1, 8))
    with pytest.raises(ValueError, match="20190109"):
        download._check_shfe(tmp_path, start, dt.date(2019, 1, 9))
    (tmp_path / "shfe_futures_2018_x.zip").unlink()
    with pytest.raises(ValueError, match="2018"):
        download._check_shfe(tmp_path, start, dt.date(2019, 1, 8))
