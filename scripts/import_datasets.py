#!/usr/bin/env python3
"""Load Assignment 1 JSON data and the nine F1DB CSV collections into MongoDB."""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from pymongo import MongoClient

ROOT = Path(__file__).resolve().parents[1]
client = MongoClient("mongodb://127.0.0.1:27017", serverSelectionTimeoutMS=10000)
client.admin.command("ping")


def import_json_array(database: str, collection: str, path: Path) -> None:
    rows = json.loads(path.read_text(encoding="utf-8"))
    target = client[database][collection]
    target.delete_many({})
    if rows:
        target.insert_many(rows)
    print(f"{database}.{collection}: imported {len(rows)} documents")


def cast_value(value: str | None):
    if value is None or value.strip() == "":
        return None
    value = value.strip()
    lowered = value.lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    if re.fullmatch(r"-?\d+", value):
        return int(value)
    if re.fullmatch(r"-?(?:\d+\.\d*|\d*\.\d+)(?:[eE][+-]?\d+)?", value):
        return float(value)
    return value


def import_csv(database: str, collection: str, path: Path) -> None:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = [{key: cast_value(value) for key, value in row.items()} for row in csv.DictReader(handle)]
    target = client[database][collection]
    target.delete_many({})
    if rows:
        target.insert_many(rows)
    print(f"{database}.{collection}: imported {len(rows)} documents")


# Assignment 1 remains unchanged.
for collection in ["customers", "products", "orders"]:
    import_json_array(
        "bdma_a1",
        collection,
        ROOT / "assignment1" / "data" / f"{collection}.json",
    )

# Assignment 2: F1DB 2015–2026, same nine-collection dataset as the reference.
F1_DATABASE = "F1_analytics_2015-2026"
RAW = ROOT / "assignment2" / "data" / "raw"
F1_FILES = {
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
for collection, filename in F1_FILES.items():
    import_csv(F1_DATABASE, collection, RAW / filename)

client.close()
