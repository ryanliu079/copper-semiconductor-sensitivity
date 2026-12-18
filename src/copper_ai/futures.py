"""Build continuous SHFE return series from contract-level data.

Rules (AGENTS.md section 3):
- Use the close (收盘价), never settlement (结算价).
- Returns are same-contract: r_t = ln(C_t / C_{t-1}) with both closes from
  the contract selected on day t. Never difference across two contracts.
- Contract selection / roll rule: DECISIONS.md D-001.
"""
import pandas as pd


def select_contracts(contracts: pd.DataFrame) -> pd.Series:
    """Return the selected contract code for each SHFE trading day."""
    raise NotImplementedError


def same_contract_returns(contracts: pd.DataFrame, selected: pd.Series) -> pd.Series:
    """Log close-to-close returns using the selected contract's own previous close."""
    raise NotImplementedError
