"""Deterministic imbalance-cost calculator. No LLM, no network, no randomness.

Owns: given scheduled and actual positions per block (or a proposed deviation) and the
imbalance rules in force on that date, return the exact cost with a per-component breakdown
and the rule reference that justifies each rate.

Must NOT: guess. If any rule value needed for the date is None in configs/imbalance_rules.yaml,
raise a clear error naming the missing field. A silent default would corrupt every backtest number.
Must NOT: call the retriever. The regulation agent cites clauses; this module calculates.

Used by: the optimiser (expected imbalance cost), settlement (realised cost), and the
`imbalance_quote` agent tool.

DECISION(ADR-0003): rules encoding and versioning by effective date.
VERIFY: sign convention, whether one reBAP applies to long and short positions or two prices,
caps and scarcity components, and the rules in force per backtest day.

Invariants (see tests/unit/test_imbalance.py):
  * deviation == 0 in every block => total == 0
  * total == sum of segment amounts
  * the sign convention is explicit: a short position pays, a long position is paid, at the
    price the determination specifies (VERIFY; the price itself can be negative)
"""

from __future__ import annotations

from datetime import date

from blockwise.config import ImbalanceRules
from blockwise.schemas import ImbalanceQuote


def rules_in_force(rules_by_period: list[ImbalanceRules], day: date) -> ImbalanceRules:
    """Pick the rule set whose effective period contains ``day``."""
    raise NotImplementedError


def quote_imbalance_cost(
    target_date: date,
    scheduled_mw: list[float],
    actual_mw: list[float],
    reference_price_eur_per_mwh: list[float],
    rules: ImbalanceRules,
) -> ImbalanceQuote:
    """Imbalance cost in EUR for one delivery day of scheduled vs actual positions.

    Inputs are lists in MW, one per block (length blocks_in_day(target_date)). Energy per block
    = MW * 0.25 h.
    """
    raise NotImplementedError


def marginal_imbalance_cost_eur_per_mwh(
    deviation_mw: float,
    scheduled_mw: float,
    reference_price_eur_per_mwh: float,
    rules: ImbalanceRules,
) -> float:
    """Slope of the cost at a given deviation. Needed to see whether it is convex (ADR-0005)."""
    raise NotImplementedError
