"""Build continuous SHFE return series from contract-level data.

Rules (AGENTS.md section 3):
- Use the close (收盘价), never settlement (结算价).
- Returns are same-contract: r_t = ln(C_t / C_{t-1}) with both closes from
  the contract selected on day t. Never difference across two contracts.
- Contract selection / roll rule: DECISIONS.md D-001.
"""
import numpy as np
import pandas as pd

PRODUCTS = ("cu", "zn", "al", "au")


def _wide(contracts: pd.DataFrame, value: str) -> pd.DataFrame:
    """Sessions by contract, columns in delivery order (yymm). Raises on duplicate contract-dates."""
    if contracts.duplicated(["contract", "date"]).any():
        raise ValueError("duplicate contract-dates")
    return contracts.pivot(index="date", columns="contract", values=value).sort_index().sort_index(axis=1)


def select_contracts(contracts: pd.DataFrame) -> pd.Series:
    """Contract with the highest prior-session open interest for each trading day of one product.

    Ties go to the nearest delivery month. The first day is missing.
    """
    oi = _wide(contracts, "open_interest")
    # idxmax keeps the first maximum, and columns run from nearest to furthest delivery
    top = oi.dropna(how="all").idxmax(axis=1).reindex(oi.index)
    return top.shift(1).rename("contract")


def same_contract_returns(contracts: pd.DataFrame, selected: pd.Series) -> pd.Series:
    """Log close-to-close returns using the selected contract's own previous close.

    NaN if the contract has no positive close on either day; gaps are never bridged.
    """
    close = _wide(contracts, "close")
    returns = np.log(close.where(close > 0)).diff()
    selected = selected.reindex(returns.index)
    column = returns.columns.get_indexer(selected)  # -1 when nothing is selected
    values = returns.to_numpy()[np.arange(len(returns)), column]
    return pd.Series(np.where(column >= 0, values, np.nan), index=returns.index, name="ret")


def shfe_returns(contracts: pd.DataFrame, products: tuple[str, ...] = PRODUCTS) -> pd.DataFrame:
    """Daily returns, by default cu_ret, zn_ret, al_ret and au_ret, from the full contract table."""
    product = contracts["contract"].str[:2]
    sessions = pd.DatetimeIndex(sorted(contracts["date"].unique()))
    out = {}
    for p in products:
        table = contracts[product == p]
        if table.empty:
            raise ValueError(f"no {p} contracts")
        # A session missing for one product must give NaN, not a return bridging the hole.
        absent = sessions.difference(pd.DatetimeIndex(table["date"]))
        if len(absent):
            filler = pd.DataFrame({"contract": table["contract"].iloc[0], "date": absent})
            table = pd.concat([table, filler], ignore_index=True)
        out[f"{p}_ret"] = same_contract_returns(table, select_contracts(table))
    return pd.DataFrame(out).rename_axis("date")
