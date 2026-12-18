"""Download raw series into data/raw/ unchanged and log each in MANIFEST.md.

The only module allowed to make network calls. Sources (AGENTS.md section 3):
- SHFE daily data by contract: CU, ZN, AL, AU (AKShare as a cross-check)
- FRED: SP500, NASDAQSOX, DTWEXBGS, DGS10 (read with na_values=".")
- yfinance: SMH, SOXX (adjusted closes)
- AKShare/Sina: CSI 300 (sh000300)
"""


def download_fred(series: str) -> None:
    raise NotImplementedError


def download_etfs(tickers: list[str]) -> None:
    raise NotImplementedError


def download_csi300() -> None:
    raise NotImplementedError


def download_shfe(product: str) -> None:
    raise NotImplementedError


def download_all() -> None:
    raise NotImplementedError
