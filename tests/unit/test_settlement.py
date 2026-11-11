"""Phase 3. Settlement is the referee for every policy, so its invariants are strict.

Test-data contract (define it the same way in settlement.py): scheduled drawal in a block =
ppa + day_ahead + intraday + bess_discharge - bess_charge (MW). Breakdown keys include "day_ahead".
"""

import pytest

from blockwise.backtest.settlement import settle_day
from blockwise.schemas import DayActuals

pytestmark = pytest.mark.xfail(raises=NotImplementedError, reason="Phase 3 not implemented")


def _actuals(day, demand_mw=100.0, da_price=80.0, intraday_price=90.0) -> DayActuals:
    return DayActuals(
        target_date=day,
        actual_net_demand_mw=[demand_mw] * 96,
        day_ahead_price_eur_per_mwh=[da_price] * 96,
        intraday_price_eur_per_mwh=[intraday_price] * 96,
        rebap_eur_per_mwh=[100.0] * 96,
    )


def test_schedule_matching_actual_demand_has_zero_imbalance_cost(
    day, make_schedule, supplier, imbalance_rules
):
    result = settle_day(make_schedule(), _actuals(day, demand_mw=100.0), supplier, imbalance_rules)
    assert result.imbalance_cost_eur == 0.0


def test_day_ahead_volume_settles_at_actual_price_not_forecast(
    day, make_schedule, supplier, imbalance_rules
):
    # 30 MW * 0.25 h * 96 blocks * 80 EUR/MWh
    result = settle_day(
        make_schedule(day_ahead_mw=30.0), _actuals(day, da_price=80.0), supplier, imbalance_rules
    )
    assert result.breakdown_eur["day_ahead"] == pytest.approx(30.0 * 0.25 * 96 * 80.0)


def test_total_is_purchase_plus_imbalance(day, make_schedule, supplier, imbalance_rules):
    r = settle_day(make_schedule(), _actuals(day, demand_mw=110.0), supplier, imbalance_rules)
    assert r.total_cost_eur == pytest.approx(r.purchase_cost_eur + r.imbalance_cost_eur)


def test_larger_demand_miss_never_costs_less(day, make_schedule, supplier, imbalance_rules):
    costs = [
        settle_day(
            make_schedule(), _actuals(day, demand_mw=100.0 + d), supplier, imbalance_rules
        ).imbalance_cost_eur
        for d in (0.0, 5.0, 20.0)
    ]
    assert costs == sorted(costs)
