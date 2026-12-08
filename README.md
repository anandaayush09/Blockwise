# BlockWise

> Block-wise power procurement copilot for German suppliers (balance-responsible parties).

**Status:** skeleton. Nothing is implemented yet; see [ROADMAP.md](ROADMAP.md).

| | |
|---|---|
| Live demo | _TODO: link (Phase 11)_ |
| 2-minute video | _TODO: link (Phase 11)_ |
| Failure post | _TODO: link to the post in `posts/` (Phase 11)_ |

## What it does

_TODO (2-3 sentences, your words)._ A German supplier buys power for every quarter-hour of the delivery day (92, 96 or 100 blocks, depending on daylight saving time) across long-term PPAs, the day-ahead auction, the intraday market and battery storage (BESS). It overpays at peak prices and pays the imbalance price (reBAP) when actual consumption misses the schedule. BlockWise forecasts net position and prices, computes imbalance costs, optimises the purchase split, and has an agent explain the schedule for an operator to approve.

**Design rule:** the LLM never does arithmetic. It chooses which tools to call and explains their results; deterministic code produces every number. See [ADR-0001](docs/decisions/0001-llm-never-does-arithmetic.md).

## Architecture

```mermaid
flowchart LR
    subgraph Data
      MKT[(Day-ahead / intraday / reBAP history)] --> Store
      Dem[(Demand, solar, wind)] --> Store
      Wx[(Weather)] --> Store
      Store[(Time-series store<br/>as-of reads)]
    end
    subgraph Tools["Deterministic tools (all numbers come from here)"]
      F[Net-position forecast<br/>P10/P50/P90 per block]
      P[Price forecast<br/>day-ahead + intraday per block]
      D[Imbalance-cost calculator<br/>rules-as-code]
      O[MILP optimiser<br/>PPA / day-ahead / intraday / BESS]
      C[Constraint checker]
    end
    Store --> F & P
    F & P & D --> O --> C
    subgraph Agents["LLM layer (chooses tools, explains, cites)"]
      MA[Market agent]
      RA[Regulation agent<br/>RAG over imbalance rules (DE/EN)]
      CA[Critic agent]
    end
    MA -. calls .-> P
    RA -. cites .-> D
    CA -. reads .-> C
    CA --> Op{{Operator approves / rejects}}
    Op --> Audit[(Postgres: plans, approvals, call logs)]
```

_TODO: replace with your own diagram once the design settles; keep it truthful to what is built._

## Evaluation

All rows start empty and are filled by `evals/run_evals.py` and the backtest. Numbers here must come from a reproducible run.

| Component | Metric | Baseline | BlockWise | Notes |
|---|---|---|---|---|
| Net-position forecast (day-ahead) | MAPE / pinball loss | _TODO_ | _TODO_ | |
| Day-ahead price forecast | MAE (EUR/MWh) | _TODO_ | _TODO_ | |
| Intraday price forecast | MAE (EUR/MWh) | _TODO_ | _TODO_ | |
| Regulation RAG | context recall / faithfulness | _TODO_ | _TODO_ | RAGAS |
| Regulation RAG | citation accuracy | - | _TODO_ | clause cited actually supports the answer |
| Critic | injected-violation detection rate | - | _TODO_ | |
| Agent | tool-routing accuracy | - | _TODO_ | adversarial prompts |
| Agent | ungrounded numbers per explanation | - | _TODO_ | target 0 |
| Cost / latency | EUR and seconds per plan run | - | _TODO_ | |

### Backtest (EUR)

| Period | Baseline cost (EUR) | BlockWise cost (EUR) | Savings (EUR) | Savings (%) | Oracle gap captured |
|---|---|---|---|---|---|
| _TODO_ | _TODO_ | _TODO_ | _TODO_ | _TODO_ | _TODO_ |

## Key decisions and why

See [docs/decisions/](docs/decisions/README.md). _TODO: summarise the five that matter most, in your words._

## What broke and how I fixed it

_TODO: the one failure that taught you the most; also published as a post in `posts/`._

## What I'd change at scale

_TODO: see [docs/system-design.md](docs/system-design.md)._

## Local development

```bash
uv sync --extra dev
uv run pytest
uv run ruff check . && uv run ruff format --check .
```

Full stack (Phase 4 onward): `cp .env.example .env`, edit it, then `docker compose up`.

## Testing

`tests/unit` (pure logic), `tests/agents` (scripted fake LLM; never a paid call), `tests/integration` (FastAPI TestClient). LLM-graded evals are separate (`evals/`).

## Deployment, environments and rollback

See [docs/runbook.md](docs/runbook.md). Required variables: [.env.example](.env.example).

## Data sources and licences

Raw data is not redistributed; it is gitignored and re-downloaded from the sources below (see [data/README.md](data/README.md)).

- Load, generation, forecasts and day-ahead prices: Bundesnetzagentur | SMARD.de, licensed CC BY 4.0.
- Imbalance price (reBAP) and intraday index (ID-AEP): netztransparenz.de. No data licence found; the site carries a copyright notice, so the values are not redistributed here.
- Weather forecasts: Open-Meteo (previous-runs API), CC BY 4.0. Free for non-commercial use.

## Docs

[architecture](docs/architecture.md) · [system design](docs/system-design.md) · [domain primer](docs/domain-primer.md) · [assumptions](docs/assumptions.md)
