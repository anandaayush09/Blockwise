"""Day-ahead, intraday and reBAP price history ingestion.

Owns: turning whatever source ADR-0002 selects into validated block-level price rows
(market, date, block, price_eur_per_mwh, published_at).

Must NOT: drop the publication time. ``published_at`` is what makes as-of reads possible.
Must NOT: silently fill gaps; report them.
Must NOT: use the reBAP for a day before it was published (it lags delivery; see
configs/backtest.yaml ``rebap_publication_lag``).

DECISION(ADR-0002): data source per market (SMARD / ENTSO-E / Energy-Charts / netztransparenz,
or a paid feed for full intraday data).
VERIFY: the day-ahead auction is hourly before delivery day 2025-10-01 and 15-minute after;
whether free intraday history is 15-minute or only hourly averages.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd


async def fetch_prices(market: str, start: date, end: date) -> pd.DataFrame:
    """Download raw price data for ``market`` ("day_ahead", "intraday" or "rebap") between the dates.

    Columns: market, date, block, price_eur_per_mwh, published_at.
    """
    raise NotImplementedError


def validate_prices(df: pd.DataFrame) -> pd.DataFrame:
    """Check block range against blocks_in_day, duplicates, missing blocks, and price limits.

    Raise on corruption; report gaps.
    """
    raise NotImplementedError


def save_prices(df: pd.DataFrame, root: Path) -> Path:
    """Write validated prices as parquet under ``root`` and return the path."""
    raise NotImplementedError
