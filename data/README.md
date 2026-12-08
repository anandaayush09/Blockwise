# Data

Raw and processed data are gitignored. Only READMEs are committed. Fill the inventory in Phase 0, before designing anything.

Target market: Germany (DE-LU). The archived India datasets (`data/raw/` Grid-India and Karnataka SLDC files, `data/Karnataka-SLDC/`) are kept for reference only; see [docs/archive/india/README.md](../docs/archive/india/README.md).

| Series | Granularity | Source (URL) | Licence / terms | Period available | Gaps or revisions | Local path |
|---|---|---|---|---|---|---|
| Day-ahead price (DE-LU) | 15 minutes from 2025-10-01; hourly values repeated before | [SMARD](https://www.smard.de/en/downloadcenter/download-market-data/) | [CC BY 4.0](https://www.smard.de/en/datennutzung), credit "Bundesnetzagentur \| SMARD.de" | 2023-10-01 to 2026-11-28 (local days; last day partial) | All of 2026-11-21 blank (96 quarter-hours). `DE/AT/LU` column empty | `raw/CSV Files/05_*.csv` |
| Intraday price (ID-AEP index) | 15 minutes | [netztransparenz.de](https://www.netztransparenz.de/en/Balancing-Capacity/Imbalance-price) | No data licence found; copyright notice applies ([terms](#netztransparenzde-usage-terms-checked-2026-12-08)) | 2020-07-01 to 2026-11-28 | No gaps or blanks. Revisions unverified. Late trades only; full intraday history is paid | `raw/CSV Files/08_*.csv` |
| reBAP (imbalance price) | 15 minutes | [netztransparenz.de](https://www.netztransparenz.de/en/Balancing-Capacity/Imbalance-price) | No data licence found; copyright notice applies ([terms](#netztransparenzde-usage-terms-checked-2026-12-08)) | 2014-01-01 to 2026-11-14 | No gaps; 2026-11-15 not yet published. Values can be revised until the 20th working day of the following month | `raw/CSV Files/07_*.csv` |
| Load (actual and TSO forecast), Germany | 15 minutes, MWh per interval | [SMARD](https://www.smard.de/en/downloadcenter/download-market-data/) | [CC BY 4.0](https://www.smard.de/en/datennutzung), credit "Bundesnetzagentur \| SMARD.de" | 2023-10-01 to 2026-11-28 (local days; last day partial) | Actual: last 11 intervals blank. Forecast: none. National series; the portfolio proxy is the TransnetBW row below | `raw/CSV Files/01_*.csv`, `02_*.csv` |
| Load (actual and TSO forecast), TransnetBW (portfolio proxy, ADR-0002) | 15 minutes, MWh per interval | [SMARD](https://www.smard.de/en/downloadcenter/download-market-data/) | [CC BY 4.0](https://www.smard.de/en/datennutzung), credit "Bundesnetzagentur \| SMARD.de" | 2023-10-01 to 2026-11-28 (full local days) | Grid load: none, actual or forecast. Blanks: forecast residual load 96, actual pumped storage and residual load 1 each | `raw/CSV Files/10_*.csv`, `11_*.csv` |
| Solar and wind generation (actual and day-ahead forecast), Germany | 15 minutes, MWh per interval | [SMARD](https://www.smard.de/en/downloadcenter/download-market-data/) | [CC BY 4.0](https://www.smard.de/en/datennutzung), credit "Bundesnetzagentur \| SMARD.de" | 2023-10-01 to 2026-11-28 (local days; last day partial) | Actual: last 10 intervals blank. Forecast: none. `Nuclear` column mostly empty | `raw/CSV Files/03_*.csv`, `04_*.csv` |
| Installed capacity, Germany | 15 minutes (one value repeated) | [SMARD](https://www.smard.de/en/downloadcenter/download-market-data/) | [CC BY 4.0](https://www.smard.de/en/datennutzung), credit "Bundesnetzagentur \| SMARD.de" | 2025-10-01 to 2026-11-28 | `Nuclear` column empty | `raw/CSV Files/06_*.csv` |
| Weather (forecasts as issued and latest run), 10 points | hourly | [Open-Meteo Previous Runs API](https://open-meteo.com/en/docs/previous-runs-api) | CC BY 4.0, non-commercial free tier (VERIFY) | 2024-01-01 to 2026-11-28 (UTC) | Day-1/day-2 columns empty at the start (until late January; wind until mid February 2024). No later blanks. No observed weather | `raw/weather/09_*.csv` |
| Holidays | daily | `holidays` Python package | n/a | not generated yet | n/a | none |
| Imbalance regulation text(s) | n/a | netztransparenz.de, BNetzA, EUR-Lex (links in the domain primer) | check before committing any | not downloaded | amendments | `regulations/` (empty) |

Blank-value counts were checked on the UTC-converted files on 2026-12-08.

Folders: `raw/` as downloaded; `interim/` cleaned; `processed/` features and forecasts; `snapshots/` the frozen days used by the public demo; `regulations/` source PDFs (check redistribution terms before committing any).

## SMARD download log (2026-11-28)

Files are in `raw/CSV Files/` (semicolon-separated, English number format, local Berlin timestamps, no metadata rows). The older `raw/Excel Files/` copies (31 Jan 2026 start, 10 metadata rows) are superseded.

| Series | SMARD category | Region | Files (history / backtest) |
|---|---|---|---|
| Actual load | Electricity consumption / Actual consumption | Germany | 2023-10-01 to 2025-10-01 / 2025-10-01 to 2026-11-28 |
| Load forecast | Electricity consumption / Forecasted consumption | Germany | same |
| Actual generation | Electricity generation / Actual generation | Germany | same |
| Generation forecast (day-ahead) | Electricity generation / Forecasted generation Day-Ahead | Germany | same |
| Day-ahead price | Market / Day-ahead prices | DE-LU | same |
| Installed capacity | Electricity generation / Installed generation capacity | Germany | backtest file only |

Findings from profiling (verified):
- SMARD treats the end date as the end of that day in the browser's timezone (IST here). Each history file runs 82 quarter-hours past 2025-10-01 00:00, so the two files overlap on 1 Oct 2025 (dedupe), and the latest file ends on a partial day (28 Nov 2026).
- Cells with `-` mean not yet published (last few hours of actual load and generation). `Nuclear` and `DE/AT/LU` are `-` throughout: drop them.
- Day-ahead price is hourly before 2025-10-01 (99.9% of hours have one price for all four quarters) and genuinely quarter-hourly after. Do not treat the older prices as quarter-hour information.
- DST days have the right row counts (92 on 2024-03-31 and 2026-03-29, 100 on 2024-10-27 and 2026-10-25). Local timestamps repeat on fall-back days, so key on UTC (ADR-0015).
- DE-LU price is missing for the whole of 2026-11-21 (96 quarter-hours). Treat as a data gap.
- Installed capacity repeats one value per quarter-hour; reduce it to change points.

## TransnetBW download log (2026-12-08)

Files `10_transnetbw_actual_load_*.csv` and `11_transnetbw_load_forecast_*.csv`, same format as the national SMARD files. Fetched by POST to `https://www.smard.de/nip-download-manager/nip/download/market-data` (the request behind the download center) with region `TransnetBW`, resolution `quarterhour`, module IDs 5000410, 5004387, 5004359 (actual) and 6000411, 6004362 (forecast), for 2023-10-01 to 2025-10-01 and 2025-10-01 to 2026-11-29 (Berlin midnights). Unlike the national files they do not overlap, and there is no "incl. hydro pumped storage" column.

- 110,884 quarter-hours each, no gaps or duplicates after UTC conversion.
- Average actual grid load October 2025 to September 2026: 6,474 MW (6,433 to 6,476 MW in the two years before).
- The TSO forecast averages above actual load (6,923 against 6,474 MW in the same year). Mean absolute percentage error: 8.1% (6.8% over the two years before). Rescaled to the actual average (only possible in hindsight), the same-year error falls to 4.9%, so much of it is a level offset. Check the cause before using it as a benchmark.

## netztransparenz.de usage terms (checked 2026-12-08)

- No data licence (CC BY, DL-DE or similar) and no terms for reusing the CSV exports were found on the home page, the [Impressum](https://www.netztransparenz.de/de-de/Impressum), the imbalance price page or the privacy notice.
- The Impressum says site content is protected by copyright, and that reproducing pages or their content needs prior written consent from the TSOs unless the law already permits it. It does not say whether this covers the data exports. The German text is binding.
- Not readable: `/de-de/Nutzungsbedingungen` (HTTP 503) and the WebAPI portal (blank page).
- Working rule: keep the raw and converted files local (gitignored). Do not publish reBAP or ID-AEP values, including in demo snapshots, until the TSOs have confirmed in writing that it is allowed.

## reBAP download log (2026-11-28)

File: `raw/CSV Files/07_imbalance_price_reBAP_2013_to_2026_UTC.csv`, from netztransparenz.de (reBAP page, chart export "All data", time zone UTC). Semicolon-separated, German decimal comma, `N.A.` for unpublished values. Columns: `Datum;Zeitzone;von;bis;Einheit;reBAP unterdeckt;reBAP ueberdeckt`.

Findings from profiling (verified):
- 451,392 quarter-hours, 2013-12-31 23:00 UTC to 2026-11-15 22:45 UTC, no gaps, no duplicate timestamps. UTC means no DST ambiguity.
- Last published value is 2026-11-14 22:45 UTC; the final 96 rows (15 Nov) are `N.A.`. So reBAP lags SMARD by about two weeks, and the backtest window for settlement ends about 14 Nov 2026, not 28 Nov.
- From 2023-10-01 on, `unterdeckt` equals `ueberdeckt` in every row (a single symmetric price). Keep one column; VERIFY the asymmetry exception (capacity reserve) against the current model description.
- Extreme values: minimum -6,642.76 and maximum 14,999.99 EUR/MWh; 14.2% of quarter-hours are negative. VERIFY what cap applies in the determination before treating 14,999.99 as a cap.
- Leakage: this is the value as published today (possibly revised or quality-assured), not the first-published value. Ingestion must respect the publication lag (`rebap_publication_lag` in `configs/backtest.yaml`) and the assumption log should say which version is used.
- The "All data" export is generated server-side and can take several minutes.

## ID-AEP download log (2026-11-29)

File: `raw/CSV Files/08_intraday_index_ID-AEP_2020_to_2026_UTC.csv`, from netztransparenz.de (Index Ausgleichsenergiepreis page, "All data", UTC). Semicolon-separated, German decimal comma. Columns: `Datum von;(Uhrzeit) von;Zeitzone;(Uhrzeit) bis;Zeitzone;ID AEP in EUR/MWh`.

Why this index: no free bulk source of quarter-hour intraday prices (ID1/ID3) was found. EPEX history is paid, and Energy-Charts shows the charts but excludes intraday from export for licence reasons.

What it is (from the page): the TSOs' intraday price index. Volume-weighted average price of the last trades of the quarter-hour product in the German continuous intraday market, counting trades until 500 MW of volume is reached (hourly-product trades are added if the quarter-hour product trades less than 500 MW; undefined if the total is under 500 MW). It is a late-intraday price, not an early one (not ID1/ID3). VERIFY the exact current model description before quoting it.

Findings from profiling (verified):
- 224,836 quarter-hours, 2020-06-30 22:00 UTC to 2026-11-28 22:45 UTC, no gaps, no duplicates, no missing values. It runs to yesterday, unlike reBAP (lag about two weeks).
- Since 2025-10-01: min -4,340.20, max 5,393.52 EUR/MWh (heavy tails).
- Oct 2025 to mid Nov 2026 (about 39,450 joined quarter-hours): ID-AEP minus day-ahead has mean +3.85, std 88.2, 5th to 95th percentile -57 to +70 EUR/MWh. Correlation of ID-AEP with reBAP is 0.86; of day-ahead with reBAP, 0.51; of ID-AEP with day-ahead, 0.63. So ID-AEP tracks the settlement price much more closely than day-ahead does.
- The day-ahead join assumed the SMARD price file is a complete chronological quarter-hour grid starting 2025-09-30 22:00 UTC (the file passed the row-count checks); treat these figures as approximate until the loader does a proper UTC conversion.
- Leakage: ID-AEP for a quarter-hour is only known near or after delivery. It cannot be a feature for the D-1 decision. Whether the published values are revised later is unverified.

## Weather download log (2026-11-29)

File: `raw/weather/09_weather_forecasts_2024_to_2026_UTC.csv` (about 25 MB, gitignored), from the Open-Meteo **Previous Runs API** (`previous-runs-api.open-meteo.com`, no key). Terms: free for non-commercial use with attribution (CC BY 4.0), per Open-Meteo's published terms; VERIFY before publishing anything built on it.

What was pulled:
- 10 points (a design choice, not a tuned one): hamburg, kiel_sh_wind, north_sea_offshore, berlin, hannover, rhine_ruhr, leipzig, frankfurt, stuttgart, munich. They mix load centres, wind regions and solar regions; no weights or capacity-based sampling yet.
- Hourly, UTC, 2024-01-01 to 2026-11-28 (25,512 hours per point, 255,120 rows, no duplicates).
- Variables: `temperature_2m` (degC), `cloud_cover` (%), `shortwave_radiation` (W/m2), `wind_speed_100m` (**km/h**, the API default). Each in three versions: the latest model run (no suffix), `_previous_day1` (forecast issued 24 h before the valid hour) and `_previous_day2` (48 h before).
- Model: the API's default blend for Germany (not pinned to one model). VERIFY which model the archive used and whether it changed over time.

Findings from profiling (verified):
- Lead-time columns are empty at the start: temperature, cloud and radiation from 2024-01-19 12:00 (day1) and 2024-01-20 12:00 (day2); wind from 2024-02-16 06:00 and 2024-02-17 06:00. So as-issued weather does not exist for load/price history before late Jan to mid Feb 2024, and training on it has to start there.
- Wind start-up gaps differ slightly between points; there are no blank day-1/day-2 wind values from March 2024 on.
- The versions really differ: mean absolute difference from the latest run is about 0.7 degC (day1) and 1.0 degC (day2) for temperature, 3.6 and 4.7 km/h for wind, 23 and 27 W/m2 for radiation. So using the latest-run column as a feature would leak.
- Leakage design point for the day-ahead decision (gate closure 12:00 German time on D-1): `_previous_day1` for a valid hour on day D was issued 24 h earlier. That is before the decision for hours before about 12:00 on D, but after it for later hours. Choose per hour (day1 for the morning, day2 for the afternoon and evening) or use day2 throughout, and say which in the assumptions log.
- The Historical Forecast API (stitched first hours of each run) was deliberately not used: it behaves like a nowcast and would leak into a D-1 decision.

## Reproducing the downloads

SMARD (`https://www.smard.de/en/downloadcenter/download-market-data/`). The page takes a `downloadAttributes` JSON query parameter with `superCategoryId`, `subcategoryId`, `regionId`, `resolution`, `fileType`, and `from`/`to` in epoch milliseconds. IDs used:

| Series | superCategoryId, subcategoryId | regionId |
|---|---|---|
| Actual generation | 1, 1 | `DE` |
| Forecasted generation, day-ahead | 1, 2 | `DE` |
| Installed generation capacity | 1, 3 | `DE` |
| Actual consumption | 2, 5 | `DE` |
| Forecasted consumption | 2, 6 | `DE` |
| Day-ahead prices | 3, 8 | `DE-LU` |

All with `resolution` `quarterhour` and `fileType` `CSV`. Backtest window: `from` 1759269600000 (2025-10-01 00:00 Europe/Berlin), `to` 1795820400000 (2026-11-28 00:00 Berlin). History window: `from` 1696111200000 (2023-10-01 00:00 Berlin), `to` 1759269600000. One file covers at most two years. SMARD treats `to` as the end of that day in the browser's timezone, hence the overlap and partial last day noted above.

netztransparenz.de: open the reBAP page (`/de-de/Regelenergie/Ausgleichsenergiepreis/reBAP`) or the ID-AEP page (`/de-de/Regelenergie/Ausgleichsenergiepreis/Index-Ausgleichsenergiepreis`), find the export row below the first chart, tick "Alle Daten", choose time zone UTC, and click "CSV Download" once.

Open-Meteo: `GET https://previous-runs-api.open-meteo.com/v1/forecast` with `latitude`, `longitude`, `start_date`, `end_date`, `timezone=UTC` and `hourly` set to `temperature_2m`, `cloud_cover`, `shortwave_radiation`, `wind_speed_100m` plus the same four with `_previous_day1` and `_previous_day2`. Requested in half-year chunks from 2024-01-01 to 2026-11-28 per point. Points (latitude, longitude): hamburg 53.55, 10.00; kiel_sh_wind 54.32, 9.80; north_sea_offshore 54.50, 7.00; berlin 52.52, 13.41; hannover 52.37, 9.73; rhine_ruhr 51.23, 6.78; leipzig 51.34, 12.37; frankfurt 50.11, 8.68; stuttgart 48.78, 9.18; munich 48.14, 11.58. The API snaps each point to its model grid.

## Local file names

Downloads were renamed on 2026-12-07 to a numbered scheme. After downloading again, rename to match.

| Local name | Name as downloaded |
|---|---|
| `01_actual_load_2023-10_to_2025-10.csv` | `Actual_consumption_202310010000_202510012030_Quarterhour.csv` |
| `01_actual_load_2025-10_to_2026-11.csv` | `Actual_consumption_202510010000_202611281930_Quarterhour.csv` |
| `02_load_forecast_2023-10_to_2025-10.csv` | `Forecasted_consumption_202310010000_202510012030_Quarterhour.csv` |
| `02_load_forecast_2025-10_to_2026-11.csv` | `Forecasted_consumption_202510010000_202611281930_Quarterhour.csv` |
| `03_actual_generation_2023-10_to_2025-10.csv` | `Actual_generation_202310010000_202510012030_Quarterhour.csv` |
| `03_actual_generation_2025-10_to_2026-11.csv` | `Actual_generation_202510010000_202611281930_Quarterhour.csv` |
| `04_generation_forecast_dayahead_2023-10_to_2025-10.csv` | `Forecasted_generation_Day-Ahead_202310010000_202510012030_Quarterhour.csv` |
| `04_generation_forecast_dayahead_2025-10_to_2026-11.csv` | `Forecasted_generation_Day-Ahead_202510010000_202611281930_Quarterhour.csv` |
| `05_dayahead_price_2023-10_to_2025-10.csv` | `Day-ahead_prices_202310010000_202510012030_Quarterhour.csv` |
| `05_dayahead_price_2025-10_to_2026-11.csv` | `Day-ahead_prices_202510010000_202611281930_Quarterhour.csv` |
| `06_installed_capacity_2025-10_to_2026-11.csv` | `Installed_generation_capacity_202510010000_202611281930_Quarterhour.csv` |
| `07_imbalance_price_reBAP_2013_to_2026_UTC.csv` | `reBAP_all_UTC_2013-2026.csv` |
| `08_intraday_index_ID-AEP_2020_to_2026_UTC.csv` | `ID_AEP_all_UTC_2020-2026.csv` |
| `09_weather_forecasts_2024_to_2026_UTC.csv` | `openmeteo_previous_runs_2024-2026.csv` |

The superseded copies in `raw/Excel Files/` use the same numbers with the suffix `_old.xlsx`.
