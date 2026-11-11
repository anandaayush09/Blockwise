# Data

Raw and processed data are gitignored. Only READMEs are committed. Fill the inventory in Phase 0, before designing anything.

Target market: Germany (DE-LU). The archived India datasets (`data/raw/` Grid-India and Karnataka SLDC files, `data/Karnataka-SLDC/`) are kept for reference only; see [docs/archive/india/README.md](../docs/archive/india/README.md).

| Series | Granularity | Source (URL) | Licence / terms | Period available | Gaps or revisions | Local path |
|---|---|---|---|---|---|---|
| Day-ahead price (DE-LU) | 15 minutes from 2025-10-01, hourly before | SMARD / ENTSO-E / Energy-Charts (VERIFY) | SMARD: CC BY 4.0 (VERIFY) | | | data/raw/ |
| Intraday price | _TODO_ (full history is a paid EPEX product) | Energy-Charts (VERIFY) | | | | data/raw/ |
| reBAP (imbalance price) | 15 minutes | netztransparenz.de | | | quality-assured about the 20th working day of the next month (VERIFY) | data/raw/ |
| Load (actual and TSO forecast) | 15 minutes | SMARD / ENTSO-E | | | | data/raw/ |
| Solar generation (actual and forecast) | 15 minutes | SMARD / ENTSO-E | | | | data/raw/ |
| Wind generation (actual and forecast) | 15 minutes | SMARD / ENTSO-E | | | | data/raw/ |
| Weather (forecast as issued, and observed) | _TODO_ | DWD open data / Open-Meteo | | | | data/raw/ |
| Holidays | daily | `holidays` Python package | | | | data/raw/ |
| Imbalance regulation text(s) | n/a | netztransparenz.de, BNetzA, EUR-Lex | | | amendments | data/regulations/ |

Folders: `raw/` as downloaded; `interim/` cleaned; `processed/` features and forecasts; `snapshots/` the frozen days used by the public demo; `regulations/` source PDFs (check redistribution terms before committing any).
