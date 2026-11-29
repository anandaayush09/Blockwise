"""Typed configuration: environment settings and the YAML files under configs/.

Owns: parsing and validating settings, the supplier portfolio, imbalance rules and backtest protocol.

Must NOT: hide missing values. A null in a VERIFY field stays None and the code that needs
it must fail loudly (e.g. imbalance.py refuses to quote with unfilled imbalance rules) rather than
defaulting to a guess.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Environment variables (see .env.example). Secrets come only from the environment."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    environment: str = "local"
    log_level: str = "INFO"
    anthropic_api_key: str | None = None
    llm_model: str = "claude-opus-5-5"  # DECISION(ADR-0010)
    llm_budget_eur_per_run: float | None = None
    database_url: str | None = None
    redis_url: str | None = None
    sentry_dsn: str | None = None


class PpaContract(BaseModel):
    id: str
    capacity_mw: float
    min_mw: float
    variable_cost_eur_per_mwh: float


class BessSpec(BaseModel):
    power_mw: float
    energy_mwh: float
    round_trip_efficiency: float
    soc_min_frac: float
    soc_max_frac: float
    soc_initial_frac: float
    degradation_cost_eur_per_mwh: float | None = None


class MarketLimits(BaseModel):
    day_ahead_price_cap_eur_per_mwh: float | None = None
    intraday_price_cap_eur_per_mwh: float | None = None
    max_day_ahead_buy_mw: float | None = None
    max_intraday_buy_mw: float | None = None
    grid_losses_frac: float | None = None


class SupplierConfig(BaseModel):
    name: str
    portfolio_proxy: str | None = None
    ppa: list[PpaContract]
    bess: BessSpec
    market: MarketLimits


class ImbalanceComponent(BaseModel):
    name: str | None = None
    formula: str | None = None
    clause_ref: str | None = None


class ImbalanceRules(BaseModel):
    """Mirror of configs/imbalance_rules.yaml. Fields stay None until you fill them."""

    name: str | None = None
    effective_from: date | None = None
    reference_price_definition: str | None = None
    components: list[ImbalanceComponent] = []
    max_price_eur_per_mwh: float | None = None
    min_price_eur_per_mwh: float | None = None


class BacktestConfig(BaseModel):
    start: date | None = None
    end: date | None = None
    train_end: date | None = None
    day_ahead_decision_time_local: str | None = None
    naive_demand: str | None = None
    naive_procurement: str | None = None
    oracle_enabled: bool = True


def get_settings() -> Settings:
    """Return validated environment settings (cache the result)."""
    raise NotImplementedError


def load_supplier_config(path: Path) -> SupplierConfig:
    """Parse and validate configs/supplier.yaml."""
    raise NotImplementedError


def load_imbalance_rules(path: Path) -> ImbalanceRules:
    """Parse configs/imbalance_rules.yaml. Do not fill gaps with defaults."""
    raise NotImplementedError


def load_backtest_config(path: Path) -> BacktestConfig:
    """Parse configs/backtest.yaml."""
    raise NotImplementedError
