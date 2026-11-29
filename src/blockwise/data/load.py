"""Load, solar and wind generation ingestion (the inputs to net position).

Owns: validated block-level series for load, solar and wind with their publication times,
and the definition of net position = load - solar - wind (a pure function, easy to test).

Must NOT: assume the load series includes or excludes embedded (behind-the-meter) solar.
State what it includes in docs/assumptions.md (VERIFY against the SMARD/ENTSO-E definition).

DECISION(ADR-0002): which series (national, one TSO control area, standard load profiles) and
how it is scaled to a supplier portfolio. TSO load and generation forecasts are published too;
they are a free baseline for ADR-0008.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd


async def fetch_load(start: date, end: date) -> pd.DataFrame:
    """Columns: date, block, load_mw, solar_mw, wind_mw, published_at."""
    raise NotImplementedError


def net_demand_mw(load_mw: pd.Series, solar_mw: pd.Series, wind_mw: pd.Series) -> pd.Series:
    """Net position in MW: load - solar - wind, aligned on (date, block)."""
    raise NotImplementedError


def save_load(df: pd.DataFrame, root: Path) -> Path:
    raise NotImplementedError
