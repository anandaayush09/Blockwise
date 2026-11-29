"""Settle a schedule against what actually happened: the realised EUR cost of a day.

Owns: given a ``Schedule``, ``DayActuals`` and the imbalance rules in force that day, compute
purchase cost (PPA at contract cost, day-ahead at the actual clearing price, intraday at the actual price, BESS
effects) plus realised imbalance cost from actual vs scheduled drawal.

Must NOT: be shared in logic with the optimiser's expected-cost calculation. This is the
referee. It uses ONLY realised prices and actual demand, and calls regulation/imbalance.py
for imbalance so the same rules apply to every policy.

Invariants (tests/unit/test_settlement.py): a schedule that exactly matches actual demand has
zero imbalance cost; day-ahead volume settles at the actual day-ahead clearing price, not the forecast.
VERIFY how deviations relate to the market purchases in your supplier model (what is "scheduled drawal").
"""

from __future__ import annotations

from blockwise.config import ImbalanceRules, SupplierConfig
from blockwise.schemas import DayActuals, DaySettlement, Schedule


def settle_day(
    schedule: Schedule,
    actuals: DayActuals,
    supplier: SupplierConfig,
    imbalance_rules: ImbalanceRules,
) -> DaySettlement:
    raise NotImplementedError
