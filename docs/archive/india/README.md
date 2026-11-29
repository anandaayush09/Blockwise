# Archived: India (DISCOM on IEX) version of BlockWise

BlockWise started as a procurement copilot for an Indian DISCOM buying on IEX (DAM/RTM) and
settling deviations under the CERC DSM regulations. It was moved to a German supplier / balance
responsible party (BRP) because free, long, 15-minute DISCOM or state-level demand for India does
not exist publicly (see the data findings below). Nothing here is deleted.

## Why it was archived
- Karnataka SLDC dataset (Hugging Face, scraped Apr-Aug 2024): 55 of 115 days present, about 20
  near-complete days, ~10-minute cadence, `ncep_generation` duplicates `bescom`, two `-99999`
  sentinel rows, no wind series, predates the 2024 DSM regulations.
- National Grid-India series: long and 15-minute, but too smooth to stand in for a DISCOM.

## What is here
- `domain-primer.md` - India primer with your VERIFY notes (uncommitted edits preserved).
- `discom.yaml` - illustrative DISCOM portfolio.
- `dsm_rules.yaml` - DSM rules-as-data skeleton.
- Raw data stays in `data/raw/` and `data/Karnataka-SLDC/` (gitignored).

## What carried over to the German version
Architecture, tool contracts, optimiser, critic, approval flow, evals, CI/CD. What changed:
time model (92/96/100 quarter-hours, Europe/Berlin), currency (EUR), settlement (reBAP
imbalance price replaces DSM), data sources (SMARD, netztransparenz, ENTSO-E).
