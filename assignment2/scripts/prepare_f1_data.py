#!/usr/bin/env python3
"""Profile and validate the F1DB 2015–2026 CSV subset before MongoDB import."""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "assignment2" / "data" / "raw"
OUT = ROOT / "assignment2" / "outputs"

FILES = {
    "circuits": "f1db-circuits.csv",
    "constructors": "f1db-constructors.csv",
    "drivers": "f1db-drivers.csv",
    "constructor_standings": "f1db-races-constructor-standings.csv",
    "driver_standings": "f1db-races-driver-standings.csv",
    "pit_stops": "f1db-races-pit-stops.csv",
    "qualifying_results": "f1db-races-qualifying-results.csv",
    "race_results": "f1db-races-race-results.csv",
    "races": "f1db-races.csv",
}


def read_rows(collection: str) -> list[dict[str, str]]:
    path = RAW / FILES[collection]
    if not path.exists():
        raise FileNotFoundError(f"Missing source data file: {path}")
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def duplicate_count(rows: list[dict[str, str]], keys: tuple[str, ...]) -> int:
    seen: set[tuple[str, ...]] = set()
    duplicates = 0
    for row in rows:
        key = tuple((row.get(k) or "").strip() for k in keys)
        if key in seen:
            duplicates += 1
        else:
            seen.add(key)
    return duplicates


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    data = {name: read_rows(name) for name in FILES}

    race_ids = {row["id"] for row in data["races"] if row.get("id")}
    circuit_ids = {row["id"] for row in data["circuits"] if row.get("id")}
    driver_ids = {row["id"] for row in data["drivers"] if row.get("id")}
    constructor_ids = {row["id"] for row in data["constructors"] if row.get("id")}

    duplicate_checks = {
        "circuits_id": duplicate_count(data["circuits"], ("id",)),
        "constructors_id": duplicate_count(data["constructors"], ("id",)),
        "drivers_id": duplicate_count(data["drivers"], ("id",)),
        "races_id": duplicate_count(data["races"], ("id",)),
        "race_results_raceId_driverId": duplicate_count(data["race_results"], ("raceId", "driverId")),
        "qualifying_results_raceId_driverId": duplicate_count(data["qualifying_results"], ("raceId", "driverId")),
        "pit_stops_raceId_driverId_stop": duplicate_count(data["pit_stops"], ("raceId", "driverId", "stop")),
    }

    orphan_checks = {
        "race_results_race": sum(row.get("raceId") not in race_ids for row in data["race_results"]),
        "race_results_driver": sum(row.get("driverId") not in driver_ids for row in data["race_results"]),
        "race_results_constructor": sum(row.get("constructorId") not in constructor_ids for row in data["race_results"]),
        "qualifying_results_race": sum(row.get("raceId") not in race_ids for row in data["qualifying_results"]),
        "qualifying_results_driver": sum(row.get("driverId") not in driver_ids for row in data["qualifying_results"]),
        "qualifying_results_constructor": sum(row.get("constructorId") not in constructor_ids for row in data["qualifying_results"]),
        "pit_stops_race": sum(row.get("raceId") not in race_ids for row in data["pit_stops"]),
        "pit_stops_driver": sum(row.get("driverId") not in driver_ids for row in data["pit_stops"]),
        "pit_stops_constructor": sum(row.get("constructorId") not in constructor_ids for row in data["pit_stops"]),
        "races_circuit": sum(row.get("circuitId") not in circuit_ids for row in data["races"]),
    }

    race_results = data["race_results"]
    status_counts = Counter((row.get("positionText") or "MISSING") for row in race_results)
    null_fields = {
        field: sum(not (row.get(field) or "").strip() for row in race_results)
        for field in ["raceId", "year", "driverId", "constructorId", "points", "positionNumber"]
    }
    actual_starts = sum(row.get("positionText") not in {"DNS", "DNP"} for row in race_results)
    total_points = round(sum(float(row["points"]) if row.get("points") else 0 for row in race_results), 1)

    counts = {name: len(rows) for name, rows in data.items()}
    total_documents = sum(counts.values())
    duplicates_total = sum(duplicate_checks.values())
    orphans_total = sum(orphan_checks.values())

    profile = {
        "dataset": "F1DB Formula 1 Database — 2015–2026 processed subset",
        "release": "v2026.23.0",
        "license": "CC BY 4.0",
        "source": "https://github.com/f1db/f1db",
        "processed_subset_source": "https://github.com/YashAhlawat07/FORE-BDMA-F1-Performance-Analytics/tree/main/data/processed/2015-2026",
        "collection_counts": counts,
        "total_documents": total_documents,
        "race_results_status_counts": dict(status_counts),
        "race_results_null_field_counts": null_fields,
        "race_results_actual_starts_excluding_DNS_DNP": actual_starts,
        "race_results_grand_prix_points_null_as_zero": total_points,
        "duplicate_key_checks": duplicate_checks,
        "orphan_reference_checks": orphan_checks,
        "duplicate_key_total": duplicates_total,
        "orphan_reference_total": orphans_total,
        "validation_passed": total_documents == 27848 and duplicates_total == 0 and orphans_total == 0,
        "scope_note": "Processed subset covers seasons 2015–2026 inclusive. The source CSVs are retained unchanged in assignment2/data/raw."
    }
    (OUT / "dataset_profile.json").write_text(json.dumps(profile, indent=2), encoding="utf-8")
    print(json.dumps(profile, indent=2))
    if not profile["validation_passed"]:
        raise SystemExit("F1DB validation failed: inspect duplicate/orphan checks and source counts.")


if __name__ == "__main__":
    main()
