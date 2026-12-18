"""Assemble the aligned analysis panel in data/processed/."""
import pandas as pd


def build_panel() -> pd.DataFrame:
    """Columns: cu_ret, zn_ret, al_ret, au_ret, semi_ret, spx_ret, csi_ret,
    usd_ret, d_ust10, post. Indexed by SHFE trading date."""
    raise NotImplementedError
