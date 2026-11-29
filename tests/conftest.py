"""Shared fixtures.

Everything here is TEST DATA, not the regulation and not a real supplier. In particular the
imbalance rules fixture uses made-up numbers purely so invariants (zero deviation => zero cost,
total == sum of segments, ...) can be exercised. When you settle your encoding of the
imbalance rules (ADR-0003), update `imbalance_rules` so it matches your schema.
"""

from __future__ import annotations

from datetime import date, datetime

import pytest

from blockwise.config import (
    BessSpec,
    ImbalanceComponent,
    ImbalanceRules,
    MarketLimits,
    PpaContract,
    SupplierConfig,
)
from blockwise.schemas import NetDemandForecast, Schedule, ScheduleBlock
from blockwise.timeblocks import UTC

TEST_DAY = date(2025, 1, 15)  # a normal winter day: 96 blocks


@pytest.fixture(autouse=True)
def _no_real_llm_calls(monkeypatch):
    """A test suite must never be able to make a paid API call."""
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)


@pytest.fixture
def day() -> date:
    return TEST_DAY


@pytest.fixture
def supplier() -> SupplierConfig:
    return SupplierConfig(
        name="Test Supplier",
        ppa=[
            PpaContract(id="ppa_a", capacity_mw=100.0, min_mw=0.0, variable_cost_eur_per_mwh=60.0)
        ],
        bess=BessSpec(
            power_mw=20.0,
            energy_mwh=80.0,
            round_trip_efficiency=0.88,
            soc_min_frac=0.10,
            soc_max_frac=0.95,
            soc_initial_frac=0.50,
        ),
        market=MarketLimits(),
    )


@pytest.fixture
def imbalance_rules() -> ImbalanceRules:
    """FAKE rules for invariant tests only. Not from any determination."""
    return ImbalanceRules(
        name="TEST FIXTURE",
        effective_from=date(2020, 1, 1),
        reference_price_definition="test",
        components=[
            ImbalanceComponent(name="uniform_price", formula="1.0 * reference", clause_ref="TEST")
        ],
    )


@pytest.fixture
def flat_demand() -> NetDemandForecast:
    """100 MW in every block, tight quantiles."""
    return NetDemandForecast(
        target_date=TEST_DAY,
        as_of=datetime(2025, 1, 14, 8, 0, tzinfo=UTC),
        horizon="day_ahead",
        p10_mw=[95.0] * 96,
        p50_mw=[100.0] * 96,
        p90_mw=[105.0] * 96,
        model_version="test",
    )


@pytest.fixture
def make_schedule():
    """Factory for a hand-built schedule that exactly meets a flat 100 MW demand."""

    def _make(**block_overrides) -> Schedule:
        base = dict(
            ppa_mw={"ppa_a": 60.0},
            day_ahead_mw=30.0,
            intraday_mw=10.0,
            bess_charge_mw=0.0,
            bess_discharge_mw=0.0,
            bess_soc_mwh=40.0,  # 50% of 80 MWh, held constant
        )
        base.update(block_overrides)
        blocks = [ScheduleBlock(block=b, **base) for b in range(1, 97)]
        return Schedule(
            schedule_id="test-schedule",
            target_date=TEST_DAY,
            blocks=blocks,
            expected_cost_eur=0.0,
            cost_breakdown_eur={},
            inputs={},
        )

    return _make
