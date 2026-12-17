#!/usr/bin/env python3
"""Import cleaned Assignment 1 and Assignment 2 documents into MongoDB 7.0."""
from __future__ import annotations
import json
from pathlib import Path
from pymongo import MongoClient

ROOT=Path(__file__).resolve().parents[1]
client=MongoClient("mongodb://127.0.0.1:27017",serverSelectionTimeoutMS=10000)
client.admin.command("ping")

def import_array(database,collection,path):
    rows=json.loads(Path(path).read_text(encoding="utf-8"))
    target=client[database][collection]
    target.delete_many({})
    if rows: target.insert_many(rows)
    print(f"{database}.{collection}: imported {len(rows)} documents")

def import_jsonl(database,collection,path):
    rows=[json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]
    target=client[database][collection]
    target.delete_many({})
    if rows: target.insert_many(rows)
    print(f"{database}.{collection}: imported {len(rows)} documents")

for collection in ["customers","products","orders"]:
    import_array("bdma_a1",collection,ROOT/"assignment1"/"data"/f"{collection}.json")
for collection in ["customers","products"]:
    import_array("bdma_a2",collection,ROOT/"assignment2"/"data"/f"{collection}.json")
import_jsonl("bdma_a2","sales_lines",ROOT/"assignment2"/"data"/"sales_lines.jsonl")
client.close()
