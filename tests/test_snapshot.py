import io
import zipfile

import pandas as pd
import pytest

from copper_ai import download, panel, snapshot


@pytest.mark.parametrize("day", ["2022-11-10", "2026-11-12", "2023-11-10"])
def test_adjacent_thursday_or_friday_is_not_a_joint_closure(day):
    data = pd.DataFrame(1., index=pd.to_datetime([day]), columns=["spx", "semi", "smh", "usd", "ust10"])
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
