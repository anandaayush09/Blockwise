"""The single source of truth for date <-> time-block conversion.

Owns: the mapping between timestamps and quarter-hour blocks of a *local delivery day*.
The delivery day is a Europe/Berlin calendar day. Because of daylight saving time a day has
92 blocks (spring forward, last Sunday of March), 96 (normal) or 100 (fall back, last Sunday of
October). Block 1 = 00:00-00:15 local time. Timestamps are stored and exchanged in UTC; local
time is only used to decide which delivery day and block a UTC instant belongs to.

Must NOT: be bypassed. No other module may do its own block arithmetic or timezone handling.
If a bug here shifts every block by one, every downstream number is wrong, so this module
is covered by the first spec tests (tests/unit/test_timeblocks.py).

Power/energy reminder: MWh in a block = MW * HOURS_PER_BLOCK.

DECISION(ADR-0015): storage in UTC, local delivery day, and how DST days are indexed.
"""

from __future__ import annotations

from datetime import date, datetime
from zoneinfo import ZoneInfo

NORMAL_BLOCKS_PER_DAY = 96
BLOCK_MINUTES = 15
HOURS_PER_BLOCK = BLOCK_MINUTES / 60
TZ = ZoneInfo("Europe/Berlin")
UTC = ZoneInfo("UTC")


def blocks_in_day(day: date) -> int:
    """Number of quarter-hour blocks in the local delivery day: 92, 96 or 100."""
    raise NotImplementedError


def block_start(day: date, block: int) -> datetime:
    """Start of ``block`` (1..blocks_in_day(day)) on ``day`` as a tz-aware UTC datetime.

    Raises ValueError if ``block`` is outside the valid range for that day.
    """
    raise NotImplementedError


def block_of(ts: datetime) -> tuple[date, int]:
    """Return the (local delivery date, block number) that contains tz-aware ``ts``.

    ``ts`` may be in any timezone; it must be tz-aware. Naive datetimes are rejected
    (raise ValueError) rather than guessed. On fall-back days the two 02:00-03:00 hours map to
    different blocks.
    """
    raise NotImplementedError


def day_blocks(day: date) -> list[datetime]:
    """All block start times for ``day``, in order, tz-aware UTC. Length is blocks_in_day(day)."""
    raise NotImplementedError


def mw_to_mwh(mw: float) -> float:
    """Energy in one block for a constant power of ``mw`` MW."""
    raise NotImplementedError
