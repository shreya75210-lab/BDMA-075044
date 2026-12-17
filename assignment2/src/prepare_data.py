#!/usr/bin/env python3
"""Prepare UCI Online Retail workbook/CSV for MongoDB.

Download source from https://archive.ics.uci.edu/dataset/352/online+retail
and save as data/Online Retail.xlsx or data/online_retail.csv.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "outputs"
XLSX = DATA / "Online Retail.xlsx"
CSV = DATA / "online_retail.csv"


def load_source():
    if XLSX.exists():
        return pd.read_excel(XLSX, engine="openpyxl")
    if CSV.exists():
        return pd.read_csv(CSV)
    raise FileNotFoundError(
        "Download UCI Online Retail and save as "
        "assignment2/data/Online Retail.xlsx (or online_retail.csv)."
    )


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    df = load_source()
    source_rows = int(len(df))
    df.columns = [str(c).strip() for c in df.columns]

    required = ["InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate", "UnitPrice"]
    absent = [c for c in required if c not in df.columns]
    if absent:
        raise ValueError(f"Missing required columns: {absent}")

    for col in ["InvoiceNo", "StockCode", "Description"]:
        df[col] = df[col].astype("string").str.strip()
    if "Country" in df:
        df["Country"] = df["Country"].astype("string").str.strip()
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
    df["UnitPrice"] = pd.to_numeric(df["UnitPrice"], errors="coerce")
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce", utc=True)
    if "CustomerID" in df:
        df["CustomerID"] = pd.to_numeric(df["CustomerID"], errors="coerce").astype("Int64")
    else:
        df["CustomerID"] = pd.Series(pd.NA, index=df.index, dtype="Int64")

    duplicate_rows = int(df.duplicated().sum())
    missing_customer = int(df["CustomerID"].isna().sum())
    bad_dates = int(df["InvoiceDate"].isna().sum())
    bad_qty = int(df["Quantity"].isna().sum() + (df["Quantity"] <= 0).sum())
    bad_price = int(df["UnitPrice"].isna().sum() + (df["UnitPrice"] < 0).sum())
    cancelled = df["InvoiceNo"].str.upper().str.startswith("C", na=False)
    cancelled_rows = int(cancelled.sum())

    clean = df.drop_duplicates().copy()
    valid = (
        clean["InvoiceDate"].notna()
        & clean["InvoiceNo"].notna()
        & clean["StockCode"].notna()
        & clean["Quantity"].notna()
        & (clean["Quantity"] > 0)
        & clean["UnitPrice"].notna()
        & (clean["UnitPrice"] >= 0)
        & ~clean["InvoiceNo"].str.upper().str.startswith("C", na=False)
    )
    sales = clean.loc[valid].copy()
    sales["line_revenue"] = (sales["Quantity"] * sales["UnitPrice"]).round(2)
    sales["invoice_month"] = sales["InvoiceDate"].dt.strftime("%Y-%m")
    sales["invoice_date"] = sales["InvoiceDate"].dt.strftime("%Y-%m-%dT%H:%M:%SZ")

    records = []
    for row in sales.to_dict(orient="records"):
        def scalar(value):
            if pd.isna(value):
                return None
            if hasattr(value, "item"):
                return value.item()
            if hasattr(value, "isoformat"):
                return value.isoformat()
            return value

        customer = scalar(row.get("CustomerID"))
        country = scalar(row.get("Country"))
        doc = {
            "invoice_no": str(scalar(row["InvoiceNo"])),
            "stock_code": str(scalar(row["StockCode"])),
            "description": str(scalar(row["Description"]) or ""),
            "quantity": float(scalar(row["Quantity"])),
            "unit_price": float(scalar(row["UnitPrice"])),
            "line_revenue": float(scalar(row["line_revenue"])),
            "invoice_date": str(row["invoice_date"]),
            "invoice_month": str(row["invoice_month"]),
        }
        if customer is not None:
            doc["customer_id"] = int(customer)
        if country is not None:
            doc["country"] = str(country)
        records.append(doc)

    with (DATA / "retail_lines.jsonl").open("w", encoding="utf-8") as output:
        for doc in records:
            output.write(json.dumps(doc, ensure_ascii=False) + "\n")
    pd.DataFrame(records).to_csv(DATA / "retail_lines_clean.csv", index=False)

    report = {
        "source": "UCI Online Retail (Chen, 2015)",
        "source_rows": source_rows,
        "exact_duplicate_rows": duplicate_rows,
        "missing_customer_id_rows": missing_customer,
        "unparseable_invoice_dates": bad_dates,
        "invalid_or_zero_quantity_rows": bad_qty,
        "negative_or_missing_unit_price_rows": bad_price,
        "cancelled_invoice_rows": cancelled_rows,
        "clean_sales_rows": len(records),
        "excluded_from_sales_analysis": source_rows - len(records),
        "sales_rows_without_customer_id": sum(1 for doc in records if "customer_id" not in doc),
        "sales_line_revenue_total_gbp": round(sum(doc["line_revenue"] for doc in records), 2),
        "rules": [
            "Exact duplicate rows removed from analysis copy; raw count retained.",
            "Cancellation invoices (InvoiceNo begins with C) excluded from sales analysis.",
            "Missing CustomerIDs retained for product/revenue analyses but excluded from customer-level BP1.",
            "Rows with invalid date, invoice/product ID, non-positive quantity or invalid price excluded.",
            "Zero unit price is permitted and contributes zero line revenue.",
        ],
    }
    (OUT / "quality_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"\nWrote {len(records):,} clean sales lines to {DATA / 'retail_lines.jsonl'}")


if __name__ == "__main__":
    main()
