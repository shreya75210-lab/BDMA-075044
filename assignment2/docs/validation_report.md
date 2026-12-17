# Assignment 2 — Dataset Validation and Query Method

## Dataset provenance

- Primary source: [F1DB Formula 1 Database](https://github.com/f1db/f1db).
- Release: `v2026.23.0`.
- Licence: Creative Commons Attribution 4.0 International (CC BY 4.0).
- Processed scope: seasons 2015–2026 inclusive.
- Processed subset mirror: [FORE-BDMA-F1-Performance-Analytics](https://github.com/YashAhlawat07/FORE-BDMA-F1-Performance-Analytics/tree/main/data/processed/2015-2026).
- Database: `F1_analytics_2015-2026`.

## Collection profile

The subset contains 9 collections and 27,848 documents.

| Collection | Documents |
|---|---:|
| circuits | 33 |
| constructors | 23 |
| drivers | 59 |
| constructor_standings | 2,599 |
| driver_standings | 5,364 |
| pit_stops | 9,117 |
| qualifying_results | 5,190 |
| race_results | 5,207 |
| races | 256 |
| **Total** | **27,848** |

The complete profile, status distribution, missing-value counts, duplicate-key checks and orphan-reference checks are saved in `outputs/dataset_profile.json`.

## Data-quality treatment used by the analyses

- The source CSV files are retained in `data/raw/`; the data is not replaced with generated or synthetic records.
- Null Grand Prix points are treated as zero only when summing points.
- Null finishing positions are not converted to zero.
- DNS and DNP are excluded from actual-start denominators.
- DNF, DSQ and NC remain separate outcomes. After CSV type conversion, numeric classified-position values in `positionText` remain numeric while status labels remain strings; pipelines compare the status labels without filtering out numeric finish rows.
- BP2 excludes driver-constructor-season combinations with zero actual starts before calculating the team point share.
- Constructor and driver names are joined from their master collections; the source IDs remain the grouping keys.

## Reproduction

From the repository root:

```bash
python assignment2/scripts/prepare_f1_data.py
python -m pip install pymongo
python scripts/import_datasets.py
mongosh "mongodb://localhost:27017/F1_analytics_2015-2026" assignment2/mongosh/assignment2.js
```

The GitHub Actions workflow performs the same validation and execution against a temporary MongoDB 7.0 service. Its console output is committed to `outputs/mongosh_results.txt`.

## Interpretation cautions

The dataset describes recorded Formula 1 results; the pipelines identify patterns, not causal explanations. Thresholds reduce unstable small groups but do not remove differences in season length, constructor changes, driver substitutions or race conditions. A DNF does not prove a mechanical failure, and leading-driver points share does not measure driver skill in isolation.
