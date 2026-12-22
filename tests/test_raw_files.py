"""SHFE file reader, on small fixture files."""
import json
import zipfile

import pandas as pd
import pytest

from copper_ai import clean

HEAD = ["合约", "日期", "前收盘", "前结算", "收盘价", "结算价", "成交量", "持仓量"]


def _workbook(path, rows):
    width = max(map(len, rows))
    padded = [list(row) + [None] * (width - len(row)) for row in rows]
    pd.DataFrame(padded).to_excel(path, header=False, index=False)


def _zip(tmp_path, day, year, rows):
    book = tmp_path / "book.xlsx"
    _workbook(book, rows)
    with zipfile.ZipFile(tmp_path / f"shfe_futures_{year}_{day}.zip", "w") as z:
        z.write(book, "book.xlsx")
    book.unlink()


def _archive(tmp_path, day, close=101.0):
    for year in range(2017, 2019):
        _zip(tmp_path, day, year, [["title"], HEAD,
             ["cu1903", f"{year}0601", 99.0, 99.5, 100.0, 77.0, 5, 10],
             [None, f"{year}0604", 100.0, 99.5, close, 78.0, 6, 11],   # code only on the first row
             ["rb1903", f"{year}0601", 1.0, 1.0, 1.0, 1.0, 1, 1],
             ["cu1903C50000", f"{year}0601", 1.0, 1.0, 1.0, 1.0, 1, 1]])  # option


def test_reader_uses_close_and_fills_contract_codes(tmp_path):
    _archive(tmp_path, "2019-01-05")
    df = clean.load_shfe(tmp_path)
    assert df["contract"].unique().tolist() == ["cu1903"] and len(df) == 4
    row = df[df["date"] == "2018-06-04"].iloc[0]
    assert (row["close"], row["settle"], row["prev_close"], row["open_interest"]) == (101.0, 78.0, 100.0, 11)


def test_reader_finds_header_after_an_extra_first_column(tmp_path):
    _zip(tmp_path, "2019-01-05", 2018, [["title"], ["品种", *HEAD], ["cu_f", "cu1903", "20180601", 99, 99, 100, 77, 5, 10]])
    df = clean._read_workbook((str(tmp_path / "shfe_futures_2018_2019-01-05.zip"), "book.xlsx", clean.PRODUCTS))
    assert df[["contract", "close"]].values.tolist() == [["cu1903", 100]]


def test_missing_header_raises(tmp_path):
    _zip(tmp_path, "2019-01-05", 2018, [["title"], ["x", "y"]])
    with pytest.raises(ValueError, match="no header"):
        clean._read_workbook((str(tmp_path / "shfe_futures_2018_2019-01-05.zip"), "book.xlsx", clean.PRODUCTS))


def test_daily_file_fills_days_after_the_zip_only(tmp_path):
    _archive(tmp_path, "2019-01-05")
    for day, close in [("20180604", 999.0), ("20180605", 102.0)]:
        rows = [{"PRODUCTID": "cu_f  ", "DELIVERYMONTH": "1903", "CLOSEPRICE": close, "SETTLEMENTPRICE": 1,
                 "VOLUME": 1, "OPENINTEREST": 1}, {"PRODUCTID": "cu_f", "DELIVERYMONTH": "小计", "CLOSEPRICE": "",
                 "SETTLEMENTPRICE": "", "VOLUME": 1, "OPENINTEREST": 1}]
        (tmp_path / f"shfe_daily_{day}_2019-01-05.json").write_text(json.dumps({"o_curinstrument": rows}))
    df = clean.load_shfe(tmp_path).set_index("date")["close"]
    assert df["2018-06-04"] == 101.0 and df["2018-06-05"] == 102.0
