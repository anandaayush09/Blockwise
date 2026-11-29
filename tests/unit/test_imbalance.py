"""Phase 2. Invariants that must hold for ANY correct imbalance implementation.

Hand-calculated worked examples from the real regulation belong in this file too once you
have filled configs/imbalance_rules.yaml: add them yourself, with the clause cited in a comment.
"""

import pytest

from blockwise.config import ImbalanceRules
from blockwise.regulation.imbalance import marginal_imbalance_cost_eur_per_mwh, quote_imbalance_cost

pytestmark = pytest.mark.xfail(raises=NotImplementedError, reason="Phase 2 not implemented")

SCHEDULE = [100.0] * 96
REF_PRICE = [80.0] * 96


def _quote(day, rules, deviation_mw):
    actual = [100.0 + deviation_mw] * 96
    return quote_imbalance_cost(day, SCHEDULE, actual, REF_PRICE, rules)


def test_zero_deviation_costs_nothing(day, imbalance_rules):
    assert _quote(day, imbalance_rules, 0.0).total_eur == 0.0


def test_total_equals_sum_of_segments(day, imbalance_rules):
    q = _quote(day, imbalance_rules, 7.0)
    assert q.total_eur == pytest.approx(sum(s.amount_eur for s in q.segments))


def test_cost_never_decreases_with_deviation_size(day, imbalance_rules):
    totals = [_quote(day, imbalance_rules, d).total_eur for d in (0.0, 2.0, 5.0, 10.0, 25.0)]
    assert totals == sorted(totals)


def test_every_segment_names_the_rule_it_came_from(day, imbalance_rules):
    q = _quote(day, imbalance_rules, 10.0)
    assert q.segments and all(s.rule_ref for s in q.segments)


def test_refuses_to_quote_with_unfilled_rules(day):
    """Missing rule values must raise a ValueError naming the field, never fall back to a default."""
    with pytest.raises(ValueError):
        quote_imbalance_cost(day, SCHEDULE, [110.0] * 96, REF_PRICE, ImbalanceRules())


def test_marginal_cost_non_decreasing_convexity_check(imbalance_rules):
    """VERIFY against the real rules. If this fails for your real encoding, the cost is
    non-convex and the optimiser needs binaries (ADR-0005)."""
    slopes = [
        marginal_imbalance_cost_eur_per_mwh(d, 100.0, 80.0, imbalance_rules)
        for d in (1.0, 5.0, 10.0, 20.0)
    ]
    assert slopes == sorted(slopes)


def test_sign_convention_is_explicit(day, imbalance_rules):
    """A short position pays and a long position is paid at the reBAP (VERIFY against the text).

    Fix the sign convention in schemas.py first, then assert it here for both directions.
    """
    short = _quote(day, imbalance_rules, +10.0).total_eur
    long_ = _quote(day, imbalance_rules, -10.0).total_eur
    assert short * long_ < 0
