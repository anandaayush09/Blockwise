"""Typed contracts passed between components, tools, the API and the database.

These models ARE the tool contracts: an agent tool's input and output are these types, so
every number the LLM may quote has a unit-labelled field here.

Conventions
-----------
* A series has one value per quarter-hour block of the local delivery day (Europe/Berlin):
  92, 96 or 100 values depending on DST. Index 0 = block 1 (00:00-00:15 local).
  The bounds below only reject impossible lengths; the exact length for a given date is
  ``timeblocks.blocks_in_day(target_date)`` and must be checked where a series is built
  (DECISION(ADR-0015): do it in a validator here, or in the components).
* Power in MW, energy in MWh, money in EUR, prices in EUR/MWh. Units are in field names.
* Deviation = actual - scheduled; positive = long (surplus) or short position - state the
  convention from the determination you model (VERIFY).
* ``as_of`` is the information cutoff used to produce an artefact (leakage control).

Must NOT contain behaviour beyond validation. Domain logic lives in the components.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field

BlockNumber = Annotated[int, Field(ge=1, le=100)]
BlockSeries = Annotated[list[float], Field(min_length=92, max_length=100)]


class NetDemandForecast(BaseModel):
    """Net position = portfolio load - PPA solar - PPA wind, as quantiles per block."""

    target_date: date
    as_of: datetime
    horizon: Literal["day_ahead", "intraday"]
    p10_mw: BlockSeries
    p50_mw: BlockSeries
    p90_mw: BlockSeries
    model_version: str


class PriceForecast(BaseModel):
    market: Literal["day_ahead", "intraday", "rebap"]
    target_date: date
    as_of: datetime
    p10_eur_per_mwh: BlockSeries
    p50_eur_per_mwh: BlockSeries
    p90_eur_per_mwh: BlockSeries
    model_version: str


class ImbalanceSegment(BaseModel):
    block: BlockNumber
    deviation_mw: float
    component_name: str
    rate_eur_per_mwh: float
    amount_eur: float
    rule_ref: str


class ImbalanceQuote(BaseModel):
    """Result of the deterministic imbalance calculator for a proposed deviation."""

    target_date: date
    segments: list[ImbalanceSegment]
    total_eur: float
    rules_version: str  # which determination + effective date was applied


class ScheduleBlock(BaseModel):
    block: BlockNumber
    ppa_mw: dict[str, float]  # contract id -> MW
    day_ahead_mw: float
    intraday_mw: float
    bess_charge_mw: float
    bess_discharge_mw: float
    bess_soc_mwh: float  # end-of-block state of charge


class Schedule(BaseModel):
    schedule_id: str
    target_date: date
    blocks: Annotated[list[ScheduleBlock], Field(min_length=92, max_length=100)]
    expected_cost_eur: float
    cost_breakdown_eur: dict[str, float]  # e.g. ppa, day_ahead, intraday, expected_imbalance, bess
    inputs: dict[str, str]  # ids/versions of the forecasts and rules it was built from


class DayActuals(BaseModel):
    target_date: date
    actual_net_demand_mw: BlockSeries
    day_ahead_price_eur_per_mwh: BlockSeries
    intraday_price_eur_per_mwh: BlockSeries
    rebap_eur_per_mwh: BlockSeries


class DaySettlement(BaseModel):
    """Realised cost of running a schedule against what actually happened."""

    target_date: date
    purchase_cost_eur: float
    imbalance_cost_eur: float
    total_cost_eur: float
    breakdown_eur: dict[str, float]


class ConstraintViolation(BaseModel):
    constraint: str  # e.g. "energy_balance", "bess_soc_max"
    block: BlockNumber | None
    detail: str
    magnitude: float | None  # in the constraint's own unit, stated in `detail`


class CriticReport(BaseModel):
    schedule_id: str
    passed: bool
    violations: list[ConstraintViolation]
    explanation: str  # plain language; every number must be grounded in tool results
    clause_citations: list[str]


class ApprovalRecord(BaseModel):
    plan_run_id: str
    decision: Literal["approved", "rejected"]
    operator: str
    decided_at: datetime
    reason: str | None


class ToolCallRecord(BaseModel):
    plan_run_id: str
    tool: str
    inputs: dict
    output_ref: str  # pointer to the stored output
    latency_ms: float
    called_at: datetime


class LlmCallRecord(BaseModel):
    plan_run_id: str
    model: str
    prompt_version: str
    input_tokens: int
    output_tokens: int
    cost_eur: float
    latency_ms: float
    called_at: datetime
