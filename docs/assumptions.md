# Assumptions and leakage checklist

Each assumption states how it could bias the result. Add the real ones as you make them.

| # | Assumption | Direction of bias | How to test or bound it |
|---|---|---|---|
| A1 | The supplier is a price-taker in day-ahead and intraday | overstates savings | sensitivity: add price impact per MW; cap volumes at a liquidity limit |
| A2 | Portfolio load is a proxy (TSO control-area or national series scaled down, or standard load profiles) | smoother than a real portfolio, so forecast error and imbalance exposure are understated | document the scaling; compare the shape against any real portfolio data you can get |
| A3 | Free intraday history may be hourly averages, not quarter-hour trades | unknown | state which series you use; test sensitivity to the intraday price assumption |
| A4 | _TODO_ | | |

## Leakage checklist (tick before trusting any EUR number)
- [ ] Every feature for day D is available before the day-ahead decision time on D-1 (as-of read, not "latest").
- [ ] Weather features use forecasts as issued, not observed weather.
- [ ] Price and load history use first-published values, or you document revisions.
- [ ] The reBAP for a day is not used before its publication time.
- [ ] Model hyperparameters and thresholds were chosen using data before `train_end` only.
- [ ] Baseline and BlockWise see the same information set.
- [ ] Imbalance rules applied per day match the rules in force that day.
- [ ] Price limits applied the same way in forecast, optimiser and settlement.
- [ ] The oracle uses the same model and constraints, differing only in foresight.
- [ ] Hourly-to-quarter-hour handling before 2025-10-01 is documented (day-ahead was hourly then).
