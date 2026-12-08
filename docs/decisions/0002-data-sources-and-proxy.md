# ADR-0002: Data sources and portfolio proxy

- **Status:** decided (reference period for the scale factor still to confirm)
- **Date:** 2026-12-08
- **Phase:** 0

## Context
A real supplier's customer load is not public, so a public series has to stand in for the portfolio. The data must be free to download.

## Options considered

**Portfolio proxy**
1. **One TSO control area, scaled down** - real consumption of one region; less smooth than the national total, still far smoother than a real portfolio.
2. **National load, scaled down** - already downloaded; the smoothest of the real series.
3. **BDEW standard load profiles** - customer-group shapes; averages with no real day-to-day surprises.

**Intraday price**
1. **ID-AEP index** - free; reflects only the last trades before delivery.
2. **Paid exchange data** - full price history; costs money.
3. **No intraday** - day-ahead plus imbalance only.

## Decision

**Portfolio proxy:** one TSO control area.

- Control area: **TransnetBW**
- Portfolio size: **200 MW average load**
- Scale factor: about 3.1% (200 MW / 6,474 MW, the area's average from October 2025 to September 2026). One constant factor for the whole history. VERIFY the reference period: October 2025 onwards is also the backtest window.

**Why the load is scaled**

BlockWise simulates a hypothetical electricity supplier that buys power for its own customers, not procurement for a whole region. The TransnetBW series gives the shape of consumption over time; the scale factor sets the size of the supplier.

Forecasting does not need scaling: error measures in percent, such as MAPE, are the same with or without it. Scaling matters for procurement volumes, euro results and market exposure, and it makes the price-taker assumption easier to defend.

**Data sources**

| Data | Source | Notes |
|---|---|---|
| Load and load forecast | SMARD | TransnetBW (portfolio proxy) and national series downloaded |
| Solar and wind generation and forecast | SMARD | national |
| Day-ahead price (DE-LU) | SMARD | |
| reBAP | netztransparenz.de | |
| Intraday index (ID-AEP) | netztransparenz.de | |
| Weather forecasts as issued | Open-Meteo Previous Runs API | 10 points across Germany |

Licences, periods and gaps are in the inventory in [data/README.md](../../data/README.md). ENTSO-E and Energy-Charts files are not used.

**Intraday:** BlockWise evaluates near-delivery procurement decisions using ID-AEP as a proxy for the intraday market price. The available dataset does not provide historical intraday trading prices at earlier points before delivery. Consequently, the project does not evaluate the timing or profitability of intraday purchases made hours ahead of delivery.

The project keeps a provision to model decisions hours before delivery if a historical intraday price dataset is obtained.

**Missing values:** the handling rule will be decided when a missing value matters to a step. An exploratory analysis with Plotly will look for missing data and flag what it finds. Gaps already known: day-ahead price for 2026-11-21, the last hours of actual load and generation, the latest reBAP day, and the start of the as-issued weather columns.

## Why
A TSO control area offers the best balance between realistic electricity consumption patterns, forecasting complexity, and free data availability.

## Consequences
A scaling down factor was used to mimic a supplier selling electricity to a certain amount of population in a certain region of Germany meeting their demands.

**Bias from the proxy**
- A scaled regional curve is smoother than a real 200 MW portfolio: it pools far more customers, and scaling does not add the noise back. Load forecast error and imbalance cost are therefore likely to be **lower** than a real supplier would face.
- Smoothness order, easiest to forecast first: all Germany, one control area, a real supplier of this size. In a large group, one customer's rise is cancelled by another's fall; scaling the total down keeps the large group's percentage movements.
- The effect on savings (BlockWise against the baseline) is **unknown**: savings are a difference, and both policies get the same easier load, so both costs fall and the gap between them could shrink or grow.
- Euro results describe this hypothetical supplier only, not a real company.

**Price-taker assumption**
- A price-taker is too small to move the market price. At 200 MW, a miss of about 7% is about 14 MW, small beside the 500 MW of trades behind ID-AEP, so assuming the supplier does not move prices is easier to defend. It is still an assumption that favours the results (A1 in [assumptions.md](../assumptions.md)).

**Limits to carry forward**
- Solar, wind and day-ahead price are national or DE-LU series, while load is regional.
- Only one of the downloaded weather points (Stuttgart) lies in the TransnetBW area. More are needed before forecasting load.
- The TransnetBW load forecast on SMARD averaged about 450 MW above actual load from October 2025 to September 2026, cause unchecked. It is not a fair benchmark to beat until that is understood.

## What would make me revisit this
This decision is right for what is known now. If I need to account for the effect of the scaling or the effect of the TSO control area selected, I would revisit this architecture. In practice, that means any of:
- Real portfolio or customer-group load data becomes available.
- The gap between the TransnetBW forecast and actual load shows that the actual series does not measure what this project assumes.
- The series is discontinued or its definition changes within the training or backtest period.
- Results change materially when the portfolio size or the control area is varied.
- Historical intraday prices at earlier times before delivery are obtained (affects the intraday part only).

## 60-second defence
"A supplier's customer load is private, so I needed a public stand-in. I use the TransnetBW control area: real, free, quarter-hourly consumption. It is harder to predict than the national total: repeating last week's value misses by 7.1% against 5.5% for Germany, over October 2025 to September 2026. I scale it to a 200 MW average, so the project simulates one supplier and not a whole region, and its trades stay small beside the market. The main weakness is that a regional curve is smoother than a real portfolio, so my forecast error and imbalance costs are probably optimistic. I treat the euro figures as results for this simulated supplier, not as what a real company would save."

## Examples behind the reasoning

**Why a larger group is smoother.** Guess how many cups of coffee get drunk tomorrow. With 5 friends, one falling ill drops the total by 20%. With 5,000 people, some drink more and others less, and the changes largely cancel out.

```
Easiest to forecast                          Hardest to forecast
All Germany  -->  TransnetBW  -->  a real 200 MW supplier
```

**Why scaling does not add the noise back.** If demand in the region rises 5%, the scaled copy rises exactly 5%. It is a large crowd drawn small.

**Why the effect on savings is unknown.** The euro figures below are made up to show the logic; they are not results.

| | Simple method | BlockWise | Savings |
|---|---|---|---|
| Real, jumpy supplier | 100 EUR | 80 EUR | 20 EUR |
| Smoother copy | 70 EUR | 55 EUR | 15 EUR |

Here the savings shrink; with other numbers they could grow.

**Price-taker.** One shopper buying apples does not change the supermarket's price. A miss of about 14 MW beside 500 MW of trades is treated the same way.

**A forecast with a level offset.** A bathroom scale that always reads 3 kg heavy is easy to improve on, and doing so proves little. The same applies to beating the TransnetBW forecast before its 450 MW offset is explained.
