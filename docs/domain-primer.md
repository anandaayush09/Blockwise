# Domain primer: a German supplier buying power in quarter-hours

Read this end to end in Phase 0. Every item marked **VERIFY** is something to confirm against a primary source (the determination, the exchange rules, the data portal) and then write down in your own words. Nothing here is a rule you can quote; it is a map of what to look up. The earlier India version is archived in [archive/india/](archive/india/).

## 1. Who the client is
A **supplier** (Lieferant) sells electricity to end customers and must cover their consumption. Each supplier belongs to a **balancing group** (Bilanzkreis) run by a **balance-responsible party** (BRP, Bilanzkreisverantwortlicher). The BRP submits a schedule per quarter-hour; any difference between scheduled and actual position is **imbalance** and is settled at the imbalance price. BlockWise acts as the BRP's procurement copilot.

Your portfolio load is not public. ADR-0002 states what proxy you use (a TSO control-area series scaled down, BDEW standard load profiles, or national load scaled) and how it biases results.

## 2. The time grid
- Settlement and trading work in **quarter-hours** (15-minute blocks).
- The delivery day is a **local day in Europe/Berlin**. With daylight saving time a day has **92** (spring forward), **96** (normal) or **100** (fall back) quarter-hours.
- Store timestamps in **UTC**; convert to the local delivery day only to decide which day and block an instant belongs to (ADR-0015).
- Energy in a block = MW x 0.25 h = MWh. Block cost = MW x 0.25 x EUR/MWh.
- VERIFY: block numbering on DST days in each data source (SMARD, ENTSO-E, EPEX) so you do not shift by one.

The weather data has hourly temperature and cloud cover values and they are the values at that particular instant of timestamp.
I am choosing the forward fill method to cover in the intermediate quartely hour values
https://open-meteo.com/en/docs


## 3. The markets
| Market | What it is | Resolution | VERIFY |
|---|---|---|---|
| **Day-ahead** (SDAC, bidding zone DE-LU) | One auction per day for next-day delivery; one clearing price per block | **15-minute from delivery day 2025-10-01**; hourly before | gate closure time (about midday on D-1); price limits |
| **Intraday** (continuous + auctions) | Trading closer to delivery, quarter-hour products | quarter-hour | lead times and gate closure; which free data exists (full history is sold by EPEX) |
| **Balancing / imbalance** | Residual position settled after delivery at the **reBAP** | quarter-hour | sign convention; one price or two; caps; publication lag |

Gate Closure Time is 12:00 CET
The gate closure time (GCT) for the Single Day-Ahead Coupling (SDAC) day-ahead auction in the DE-LU bidding zone is 12:00 CET on the day before delivery (D-1)

Price-taker assumption: your purchases are small relative to the market, so they do not move prices. State this as A1 in [assumptions.md](assumptions.md); it overstates savings if the portfolio is large.

## 4. Net position
Net position = portfolio load - PPA solar - PPA wind. Solar and wind under pay-as-produced PPAs reduce what you must buy, but add forecast error because they depend on weather. VERIFY: whether your load series already includes embedded (behind-the-meter) solar (check the SMARD / ENTSO-E definition).

Because German Transmission System Operators (TSOs) cannot meter rooftop solar electricity generated and consumed directly behind a household or commercial meter in real time, that self-consumed portion never enters the public grid and is omitted from the live load series. (Surplus solar fed into the grid, however, is estimated by TSOs and included in both generation and grid load.)

ENTSO-E is the pan-European central data hub and association of Transmission System Operators (TSOs), whereas SMARD is Germany’s national electricity market portal that republishes ENTSO-E data in a user-friendly format. A bidding zone is a geographic region within the European power market where electricity is traded at a single uniform wholesale price without physical grid congestion limits.

## 5. Contracts and storage
- **PPA** (power purchase agreement): long-term supply at a contract price. Pay-as-produced PPAs follow the output of the plant; baseload PPAs deliver a fixed profile.
- **BESS** (battery storage): shifts energy between blocks; has power, energy, efficiency and state-of-charge limits; cannot charge and discharge at once.

## 6. Imbalance settlement
- Deviation = actual - scheduled, per quarter-hour. State the sign convention from the determination (VERIFY).
- The **reBAP** (regelzonenuebergreifender einheitlicher Bilanzausgleichsenergiepreis) is published on netztransparenz.de in EUR/MWh per quarter-hour. It can be negative.
- VERIFY from the BNetzA determination in force: how the price is formed, whether long and short positions pay the same price, caps and any scarcity component, and from which date each version applies.
- The price is published after delivery. A backtest must not use it as a feature before it was published (leakage).
- BlockWise must never treat deliberate imbalance as a profit source; the objective treats expected imbalance cost as a risk to hedge (ADR-0005).

## 7. Where the rules live (all VERIFY)
- EU Electricity Balancing Guideline (Commission Regulation (EU) 2017/2195).
- BNetzA determinations on imbalance pricing (the "BK6-..." series) and MaBiS (market rules for balancing-group accounting).
- TSO explanations on netztransparenz.de.

Many are in German; the regulation agent's RAG is cross-lingual (ADR-0007).

## 8. Units and number formats
MW (power), MWh (energy), EUR, EUR/MWh. German text writes `1.234.567,89`; English writes `1,234,567.89`. The guardrail must understand both.

## 9. VERIFY checklist
- [ ] Day-ahead gate closure and price limits
- [ ] Intraday lead times, and which intraday data is free
- [ ] reBAP formula in force on each backtest day; sign convention; caps
- [ ] reBAP publication lag
- [ ] What "load" means in the SMARD / ENTSO-E series (embedded solar?)
- [ ] DST block numbering in each source
