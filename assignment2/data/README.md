# Assignment 2 Data — F1DB 2015–2026

The `raw/` folder contains the nine CSV collections from the processed 2015–2026 F1DB subset. They match the collection set and records used by the reference assignment.

**Primary source:** [F1DB](https://github.com/f1db/f1db), release v2026.23.0, CC BY 4.0.  
**Processed subset mirror:** [FORE-BDMA-F1-Performance-Analytics](https://github.com/YashAhlawat07/FORE-BDMA-F1-Performance-Analytics/tree/main/data/processed/2015-2026).

| Collection | Source CSV | Rows |
|---|---|---:|
| circuits | f1db-circuits.csv | 33 |
| constructors | f1db-constructors.csv | 23 |
| drivers | f1db-drivers.csv | 59 |
| constructor_standings | f1db-races-constructor-standings.csv | 2,599 |
| driver_standings | f1db-races-driver-standings.csv | 5,364 |
| pit_stops | f1db-races-pit-stops.csv | 9,117 |
| qualifying_results | f1db-races-qualifying-results.csv | 5,190 |
| race_results | f1db-races-race-results.csv | 5,207 |
| races | f1db-races.csv | 256 |
| **Total** | | **27,848** |

The CSVs are retained unchanged. Run `python assignment2/scripts/prepare_f1_data.py` from repository root to create the dataset profile and validate duplicate business keys and reference relationships before import. `scripts/import_datasets.py` loads all nine collections into `F1_analytics_2015-2026`, parsing numeric and boolean fields into native values.
