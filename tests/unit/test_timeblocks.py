"""Phase 1. Remove the xfail marker when you implement timeblocks.py.

The delivery day is a Europe/Berlin calendar day: 92 blocks on spring-forward, 96 normally,
100 on fall-back. Datetimes in and out are tz-aware; block_start returns UTC.
"""

from datetime import UTC, date, datetime, timedelta

import pytest

from blockwise.timeblocks import TZ, block_of, block_start, blocks_in_day, day_blocks, mw_to_mwh

pytestmark = pytest.mark.xfail(raises=NotImplementedError, reason="Phase 1 not implemented")

NORMAL = date(2025, 1, 15)
SPRING_FORWARD = date(2026, 3, 29)  # clocks 02:00 -> 03:00, 23-hour day
FALL_BACK = date(2026, 10, 25)  # clocks 03:00 -> 02:00, 25-hour day


@pytest.mark.parametrize(
    ("day", "expected"), [(NORMAL, 96), (SPRING_FORWARD, 92), (FALL_BACK, 100)]
)
def test_blocks_in_day_follows_dst(day, expected):
    assert blocks_in_day(day) == expected
    assert len(day_blocks(day)) == expected


@pytest.mark.parametrize("day", [NORMAL, SPRING_FORWARD, FALL_BACK])
def test_blocks_are_15_minutes_apart_in_utc(day):
    starts = day_blocks(day)
    assert all(b - a == timedelta(minutes=15) for a, b in zip(starts, starts[1:], strict=False))


def test_block_1_starts_at_local_midnight():
    assert block_start(NORMAL, 1) == datetime(2025, 1, 15, 0, 0, tzinfo=TZ)
    assert block_start(NORMAL, 96) == datetime(2025, 1, 15, 23, 45, tzinfo=TZ)


def test_utc_evening_belongs_to_next_local_day_block_1():
    # 23:00 UTC in winter (CET, UTC+1) == 00:00 local next day
    ts = datetime(2025, 1, 14, 23, 0, tzinfo=UTC)
    assert block_of(ts) == (NORMAL, 1)


def test_timestamp_inside_a_block_maps_to_that_block():
    ts = datetime(2025, 1, 15, 6, 7, tzinfo=TZ)  # 06:00-06:15 is block 25
    assert block_of(ts) == (NORMAL, 25)


@pytest.mark.parametrize("day", [NORMAL, SPRING_FORWARD, FALL_BACK])
def test_roundtrip_every_block(day):
    for b in range(1, blocks_in_day(day) + 1):
        assert block_of(block_start(day, b)) == (day, b)


def test_fall_back_repeated_hour_maps_to_distinct_blocks():
    first = datetime(2026, 10, 25, 0, 30, tzinfo=UTC)  # 02:30 CEST (first pass)
    second = datetime(2026, 10, 25, 1, 30, tzinfo=UTC)  # 02:30 CET (second pass)
    assert block_of(first) != block_of(second)


def test_spring_forward_has_no_02_00_block():
    local_hours = [b.astimezone(TZ).hour for b in day_blocks(SPRING_FORWARD)]
    assert 2 not in local_hours


@pytest.mark.parametrize(
    ("day", "bad"),
    [(NORMAL, 0), (NORMAL, 97), (SPRING_FORWARD, 93), (FALL_BACK, 101), (NORMAL, -1)],
)
def test_invalid_block_rejected(day, bad):
    with pytest.raises(ValueError):
        block_start(day, bad)


def test_naive_datetime_rejected_not_guessed():
    with pytest.raises(ValueError):
        block_of(datetime(2025, 1, 15, 6, 7))


def test_mw_to_mwh_is_quarter_hour():
    assert mw_to_mwh(100.0) == pytest.approx(25.0)
