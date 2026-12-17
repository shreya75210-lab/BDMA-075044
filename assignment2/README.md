# Assignment 2 — Formula 1 Constructor Performance Analysis with MongoDB

**Student:** Shreya Khandelwal  
**Roll number:** 075044  
**Institution:** FORE School of Management  
**Programme:** PGDM (Big Data Analytics)  
**Format:** Individual assignment

## Dataset

This assignment uses the same F1DB Formula 1 dataset as the reference assignment: processed seasons 2015–2026, nine collections and 27,848 documents. The CSVs are stored in `data/raw/` and are retained unchanged.

- Primary source: [F1DB Formula 1 Database](https://github.com/f1db/f1db)
- Release: `v2026.23.0`
- Licence: CC BY 4.0
- Processed subset: [FORE-BDMA-F1-Performance-Analytics](https://github.com/YashAhlawat07/FORE-BDMA-F1-Performance-Analytics/tree/main/data/processed/2015-2026)

## Business problems and original query implementation

The assignment addresses the same two business themes as the reference, with independently structured aggregation pipelines.

### BP1 — Constructor Reliability Risk

1. [Q1 — Overall constructor reliability](queries/BP1_Q1_overall_constructor_reliability.json): compare DNF and classified-finish rates across constructors with at least 100 actual starts.
2. [Q2 — Seasonal constructor reliability](queries/BP1_Q2_seasonal_constructor_reliability.json): compare DNF rates by constructor-season for groups with at least 20 actual starts; rank constructors within each season using `$setWindowFields`.

### BP2 — Dependence on the Leading Driver

1. [Q1 — Leading-driver points concentration](queries/BP2_Q1_leading_driver_points_concentration.json): calculate the share of each constructor-season's Grand Prix points earned by its leading participating driver. The pipeline uses `$top` to select the leading and lowest-scoring participating drivers; groups require at least 30 team starts and two participating drivers.

Business definitions, thresholds and limitations are in [Business Problems and Metrics](docs/business_problems_and_metrics.md). Stage-by-stage descriptions are in [Query Pipeline Guide](queries/README.md).

## Verified findings

The three pipelines were executed successfully against MongoDB 7.0 in [GitHub Actions run 50054211501](https://github.com/shreya75210-lab/BDMA-075044/actions/runs/50054211501).

- Overall DNF comparison: 14 eligible constructors; Toro Rosso highest at 23.04% (47/204), Mercedes lowest at 6.05% (31/512).
- Seasonal DNF comparison: 122 eligible constructor-seasons; highest is Aston Martin 2026 at 47.83% (22/46).
- Leading-driver concentration: 122 eligible constructor-seasons; Red Bull 2025 has Max Verstappen contributing 389/410 GP points (94.88%). Eight groups have 100% share; read these with absolute team points.

See [the full report](reports/assignment2_report.md), [query summary](outputs/query_summary.json) and [execution transcript](outputs/mongosh_results.txt).

## Run the assignment

Requirements: Python 3.11+, MongoDB 7.0+, PyMongo and mongosh.

From the repository root:

```bash
python assignment2/scripts/prepare_f1_data.py
python -m pip install pymongo
python scripts/import_datasets.py
mongosh "mongodb://localhost:27017/F1_analytics_2015-2026" assignment2/mongosh/assignment2.js
```

For MongoDB Compass, select `race_results` and import only the `pipeline` array from each JSON wrapper. The JSON and mongosh versions implement the same three analyses.

## Evidence

- [Dataset profile and validation](outputs/dataset_profile.json)
- [MongoDB execution transcript](outputs/mongosh_results.txt)
- [Compact query summary](outputs/query_summary.json)
- [Full written report](reports/assignment2_report.md)
- [Business problems and metrics](docs/business_problems_and_metrics.md)
- [Findings and interpretation](docs/business_problems.md)
- [Validation methodology](docs/validation_report.md)
- [Pipeline stage guide](queries/README.md)

## Key methodological choices

- Actual starts exclude DNS and DNP; DNF, DSQ and NC are kept distinct.
- BP1 overall and seasonal comparisons use minimum-volume thresholds.
- BP2 counts GP points from participating drivers only and excludes sprint points.
- Leading-driver share is null when a constructor-season has zero GP points.
- Driver ID is used to break ties consistently.

## Limitations

DNF is not proof of mechanical failure. Points concentration is not a causal measure of driver skill. Car performance, reliability, strategy, driver availability and race conditions influence outcomes. Historical constructor identities are not consolidated across rebrands.

## AI-use disclosure

An AI assistant helped draft aggregation pipelines and supporting documentation. The student is responsible for reviewing the F1DB source and licence, reproducing the queries, checking the current outputs, and being able to explain every stage, calculation, threshold and limitation.
