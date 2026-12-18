"""Map US-dated and Shanghai-dated series onto SHFE trading days.

Rules (AGENTS.md section 3):
- SHFE day t = night session from the preceding working day + day session to
  15:00 Asia/Shanghai on t.
- A US series on SHFE day t takes the most recent US session whose close
  (16:00 America/New_York) is before 15:00 Asia/Shanghai on t. Use real
  timezone conversion; do not hard-code an offset (DST).
- CSI 300 shares the SHFE Shanghai date.
- When only one market is open, compound its returns into the next common day.
"""
import pandas as pd


def us_session_for_shfe_day(shfe_dates: pd.DatetimeIndex, us_dates: pd.DatetimeIndex) -> pd.Series:
    """For each SHFE date, the US session date that maps to it (or NaT)."""
    raise NotImplementedError


def compound_to_shfe_days(us_log_returns: pd.Series, shfe_dates: pd.DatetimeIndex) -> pd.Series:
    """Sum US log returns (or yield changes) falling into each SHFE day."""
    raise NotImplementedError
