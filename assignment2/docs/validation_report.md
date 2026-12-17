# Assignment 2 — Dataset Validation Report

## Source and scope

The validation script reads all nine source CSVs in assignment2/data/raw. Source: F1DB release v2026.23.0 (CC BY 4.0), processed subset 2015–2026. The files are preserved as copied source data. The script writes the machine-readable output to assignment2/outputs/dataset_profile.json.

## Checks performed

1. Collection row counts and total document count.
2. Unique IDs for circuits, constructors, drivers and races.
3. Unique composite keys for race results (raceId + driverId), qualifying results (raceId + driverId), and pit stops (raceId + driverId + stop).
4. Foreign-key integrity from race results, qualifying results and pit stops to races, drivers and constructors.
5. Foreign-key integrity from races to circuits.
6. Missing values in selected race-result fields (raceId, year, driverId, constructorId, points and positionNumber).
7. Result-status counts, actual starts and Grand Prix points total.

## Null and status policy

- Do not turn null race positions into zero. Null is not a finishing position.
- DNS and DNP are excluded when calculating actual starts, if a start denominator is used.
- DNF, DSQ and NC remain distinct status values.
- Null points contribute zero only when summing points.
- Pit-stop duration analysis excludes records with missing/non-positive timeMillis.
- Raw CSVs are not overwritten by the preparation script.

## Reproducible validation

Run:

    python assignment2/scripts/prepare_f1_data.py

The process prints and writes dataset_profile.json. It exits with a non-zero code if total rows differ from 27,848, if duplicate composite keys are found, or if any checked foreign-key relationship is orphaned. The GitHub Actions workflow also imports the nine collections into MongoDB 7.0 and runs every query script; its actual output transcript is committed in outputs/mongosh_results.txt.

## Data provenance note

The 2015–2026 processed CSV subset is mirrored in the public FORE-BDMA-F1-Performance-Analytics repository. The underlying F1DB source and licence are credited in the assignment README. The reference assignment's business questions, aggregation pipelines and written analysis are not reused.
