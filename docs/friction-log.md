# Friction log

Bottlenecks and challenges met while building BlockWise, and how each one is handled. Add an entry when something blocks or complicates the work.

## At a glance

| # | Challenge | Real problem? | Plan | State |
|---|---|---|---|---|
| 1 | Regional demand, national solar, wind and price | mostly no | keep them and say why | one choice open |
| 2 | One weather point inside the area | yes | add points before load forecasting | open |
| 3 | TransnetBW load forecast runs high | only if it is used | use an own baseline | cause unchecked |
| 4 | No free intraday price history | yes | evaluate near-delivery decisions only | accepted limit |
| 5 | No data licence for netztransparenz.de | for publishing | keep the values local | open |

Challenges 1 to 3 come with choosing one control area over the national total ([ADR-0002](decisions/0002-data-sources-and-proxy.md)). National data would have been simpler but even smoother than a real supplier's load. The price of less artificial smoothness is collecting local weather and checking the data more carefully.

## 1. Regional demand, national solar, wind and price
- **Price:** Germany and Luxembourg share one day-ahead price, which a supplier in Baden-Württemberg also pays. Using it is correct.
- **National solar and wind:** they help predict that price, which depends on the whole market.
- **Open choice:** the illustrative solar and wind contracts need an output profile, either the national shape or TransnetBW's. Decide when the contracts are modelled.

## 2. One weather point inside the area
Demand depends on local temperature and sunshine, and only Stuttgart of the ten downloaded points is in the area.

- Proposed additions: Mannheim (north), Karlsruhe (west), Freiburg (south-west), Ulm (east). Same free source, roughly 10 MB.
- Start with a simple average of the five; weight by population only if it improves the forecast.

## 3. TransnetBW load forecast runs high
From October 2025 to September 2026 the forecast on SMARD averaged about 450 MW above actual load.

- **Baseline to beat:** repeating last week's value, which misses by 7.1%.
- Leave the operator's forecast out of both the model and the baseline until the gap is explained.
- **How to investigate:** during data exploration, plot forecast minus actual by month and time of day. A steady gap suggests the two series measure different things; a changing one suggests forecasting error.

## 4. No free intraday price history
Free data gives the ID-AEP index, which reflects the last trades before delivery, not prices hours earlier. BlockWise therefore does not judge the timing of earlier intraday purchases. A provision is kept in case historical data is obtained.

## 5. No data licence for netztransparenz.de
The site carries a copyright notice and no licence for its data exports ([details](../data/README.md#netztransparenzde-usage-terms-checked-2026-12-08)). reBAP and ID-AEP values are not published until written permission exists.
