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
- Check block numbering on DST days in each data source you use, so you do not shift by one.

The phrase "block numbering on DST days must not shift by one" generally means that changing the clock must not cause subsequent delivery blocks to receive incorrect block numbers.

Daylight saving time in Germany starts on the last Sunday of March and ends on the last Sunday of October, which you can track on timeanddate's Germany Time Change page.

How It Works

• Start (Spring Forward): On the last Sunday of March at 2:00 AM, clocks move forward one hour to 3:00 AM, switching from Central European Time (CET, UTC+1) to Central European Summer Time (CEST, UTC+2).
• End (Fall Back): On the last Sunday of October at 3:00 AM, clocks move back one hour to 2:00 AM, returning to standard time (CET)

The weather data has hourly temperature and cloud cover values and they are the values at that particular instant of timestamp.
I am choosing the forward fill method to cover in the intermediate quartely hour values
https://open-meteo.com/en/docs

One exception: solar radiation is not an instant value. It is the average of the previous hour (10:00 describes 09:00 to 10:00), so move it back one hour before forward filling.

**How each data source writes time**

| Source | Timestamps | On clock-change days |
|---|---|---|
| SMARD | German local time, no offset | 02:00 is missing in March and appears twice in October; the first one is summer time (tested on grid load, 27 October 2024) |
| netztransparenz (reBAP, ID-AEP) | UTC | nothing changes |
| Open-Meteo (weather) | UTC | nothing changes |

No files from ENTSO-E or EPEX are used. Convert SMARD to UTC before joining it with the others.

**DST test:** after converting to UTC, the SMARD load, load forecast, generation, generation forecast and day-ahead price files (30 September 2023 to 28 November 2026) have no duplicate or missing 15-minute intervals. The local days 31 March 2024, 30 March 2025 and 29 March 2026 have 92 rows; 27 October 2024, 26 October 2025 and 25 October 2026 have 100.


## 3. The markets
| Market | What it is | Resolution | What to know |
|---|---|---|---|
| **Day-ahead** (SDAC, bidding zone DE-LU) | One auction per day for next-day delivery; one clearing price per block | **15-minute from delivery day 2025-10-01**; hourly before | gate closure time (about midday on D-1); price limits |
| **Intraday** (continuous + auctions) | Trading closer to delivery, quarter-hour products | quarter-hour | lead times and gate closure; which free data exists (full history is sold by EPEX) |
| **Balancing / imbalance** | Residual position settled after delivery at the **reBAP** | quarter-hour | sign convention; one price or two; caps; publication lag |

Gate Closure Time is 12:00 CET
The gate closure time (GCT) for the Single Day-Ahead Coupling (SDAC) day-ahead auction in the DE-LU bidding zone is 12:00 CET on the day before delivery (D-1)

Read this as 12:00 German time. In summer that is 12:00 CEST.

**Day-ahead price limits** (the auction cannot clear outside them):
- Highest price: +4,000 EUR/MWh.
- Lowest price: -500 EUR/MWh, changed to -600 EUR/MWh from trading day 28 May 2026 (delivery 29 May). A backtest across that date needs both.
- Sources: [ACER decision 02/2026](https://www.acer.europa.eu/sites/default/files/documents/Individual%20Decisions/ACER-Decision-02-2026-harmonised-clearing-prices-day-ahead.pdf), [announcement of -600](https://www.nemo-committee.eu/assets/files/harmonised-minimum-clearing-price-for-sdac-to-be-set-to-600-eur-per-mwh-starting-from-the-28th-may-2026-(trading-date).pdf)

**Intraday**
- Continuous trading closes shortly before delivery. Secondary sources say 5 minutes before, for trades inside a local area. VERIFY against the exchange rules.
- Free data: the ID-AEP index from netztransparenz. It is built from the last trades before delivery (at least 500 MW), so it does not show prices earlier in the day. Full trading history is paid.

Price-taker assumption: your purchases are small relative to the market, so they do not move prices. State this as A1 in [assumptions.md](assumptions.md); it overstates savings if the portfolio is large.

## 4. Net position
Net position = portfolio load - PPA solar - PPA wind. Solar and wind under pay-as-produced PPAs reduce what you must buy, but add forecast error because they depend on weather. Behind-the-meter solar is not part of the load series:

Because German Transmission System Operators (TSOs) cannot meter rooftop solar electricity generated and consumed directly behind a household or commercial meter in real time, that self-consumed portion never enters the public grid and is omitted from the live load series. (Surplus solar fed into the grid, however, is estimated by TSOs and included in both generation and grid load.)

ENTSO-E is the pan-European central data hub and association of Transmission System Operators (TSOs), whereas SMARD is Germany’s national electricity market portal that republishes ENTSO-E data in a user-friendly format. A bidding zone is a geographic region within the European power market where electricity is traded at a single uniform wholesale price without physical grid congestion limits.

## 5. Contracts and storage
- **PPA** (power purchase agreement): long-term supply at a contract price. Pay-as-produced PPAs follow the output of the plant; baseload PPAs deliver a fixed profile.
- **BESS** (battery storage): shifts energy between blocks; has power, energy, efficiency and state-of-charge limits; cannot charge and discharge at once.

## 6. Imbalance settlement
- Deviation = actual - scheduled, per quarter-hour. The official sign convention is below.

Deviation = Actual - Scheduled(per quarter hour)

Deviation = actual - scheduled

is a valid way to calculate a consumption forecast error, but its sign is opposite to the official BRP imbalance convention.

For a consumption-only portfolio, the official convention can be represented as:
BRP Imbalance = Scheduled Consumption - Actual Consumption

The governing reference is Article 54(6) of Commission Regulation (EU) 2017/2195, the Electricity Balancing Guideline. VERIFY the paragraph number.

Negative imbalance: BRP shortage.
Positive imbalance: BRP surplus.

- The **reBAP** (regelzonenuebergreifender einheitlicher Bilanzausgleichsenergiepreis) is published on netztransparenz.de in EUR/MWh per quarter-hour. It can be negative.
- What the method covers: how the price is formed, whether long and short positions pay the same price, caps and any scarcity component, and from which date each version applies.

Germany calculates **reBAP** every 15 minutes using three components: **Module 1** reflects the cost of activated balancing energy (aFRR/mFRR), **Module 2** incorporates German Intraday market prices to incentivise suppliers to correct their positions, and **Module 3** adds a scarcity component when the grid faces severe imbalances. For an overall grid shortage, the highest of the three components is selected; for a surplus, the lowest is selected. Generally, the same reBAP applies to both long and short positions, although specific capacity-reserve conditions can trigger asymmetric pricing. Regulatory price constraints and special scarcity-related rules apply, but there is no single universal fixed cap. The methodology has evolved through several BNetzA determinations, with the current published TSO methodology implemented from **8 December 2022** and subsequently updated.

More detail, from the [TSO model description](https://www.netztransparenz.de/xspproxy/api/staticfiles/ntp-relaunch/dokumente/regelenergie/ausgleichsenergiepreis/model_description_of_the_rebap_calculation_since_01.11.2023.pdf) that applies from 1 November 2023 (earlier days, such as October 2023, use the previous version):

- Module 2 is the ID-AEP plus a markup in a shortage, or minus it in a surplus. The markup is 25% (at least 10 EUR/MWh) once the grid imbalance reaches 500 MW, and smaller below that.
- Module 3 applies only when the grid imbalance reaches 80% of the planned reserve. It is then a minimum price in a shortage and a maximum price in a surplus.
- If the capacity reserve is activated, the price for being short is at least 19,998 EUR/MWh.

**Who pays**

| reBAP | Balancing group is short | Balancing group is long |
|---|---|---|
| Positive | BRP pays the TSO | TSO pays the BRP |
| Negative | TSO pays the BRP | BRP pays the TSO |

In the downloaded data, the short and long prices are identical in every quarter-hour from October 2023.

**Publication lag:** quality-checked values appear from about the 8th working day and can change until the 20th working day of the following month ([netztransparenz](https://www.netztransparenz.de/en/Balancing-Capacity/Imbalance-price)). So the reBAP is never known when the day-ahead decision is made.

- The price is published after delivery. A backtest must not use it as a feature before it was published (leakage).
- BlockWise must never treat deliberate imbalance as a profit source; the objective treats expected imbalance cost as a risk to hedge (ADR-0005).

## 7. Where the rules live
- EU Electricity Balancing Guideline (Commission Regulation (EU) 2017/2195).
- BNetzA determinations on imbalance pricing (the "BK6-..." series) and MaBiS (market rules for balancing-group accounting).
- TSO explanations on netztransparenz.de.

Links:
- [Electricity Balancing Guideline](https://eur-lex.europa.eu/eli/reg/2017/2195)
- [BNetzA determination BK6-21-192](https://www.bundesnetzagentur.de/DE/Beschlusskammern/1_GZ/BK6-GZ/2021/BK6-21-192/BK6-21-192_beschluss_vom_28.04.2022.pdf?__blob=publicationFile&v=1), the basis of the current reBAP method
- [netztransparenz imbalance price page](https://www.netztransparenz.de/en/Balancing-Capacity/Imbalance-price)
- [SMARD definition of consumption (grid load)](https://www.smard.de/page/en/wiki-article/5884/6036/electricity-consumption)

Many are in German; the regulation agent's RAG is cross-lingual (ADR-0007).

## 8. Units and number formats
MW (power), MWh (energy), EUR, EUR/MWh. German text writes `1.234.567,89`; English writes `1,234,567.89`. The guardrail must understand both.

## 9. VERIFY checklist
- [x] Day-ahead gate closure and price limits
- [ ] Intraday lead times
- [x] Which intraday data is free
- [x] reBAP formula in force on each backtest day; sign convention; caps
- [x] reBAP publication lag
- [x] What "load" means in the SMARD / ENTSO-E series (embedded solar?)
- [x] DST block numbering in each source

## 10. Still to be verified
- **Intraday closing time:** confirm in the exchange rules how long before delivery continuous trading closes (secondary sources say 5 minutes).
- **ID-AEP publication and revisions:** how soon values are published and whether they change later. This decides when a backtest may use them.
- **Article 54(6):** confirm that this paragraph of Regulation (EU) 2017/2195 defines the imbalance sign.
