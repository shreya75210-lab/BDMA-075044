#!/usr/bin/env python3
"""Generate a second synthetic e-commerce dataset and clean it for MongoDB."""
from __future__ import annotations
import csv, json, random
from datetime import datetime, timedelta
from pathlib import Path

SEED=75210
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"; OUT=ROOT/"outputs"
CATEGORIES=["Home","Beauty","Electronics","Fashion","Fitness","Kitchen"]
CHANNELS=["Website","Mobile App","Marketplace"]
REGIONS=["North","South","East","West","Central"]

def make_raw():
    r=random.Random(SEED)
    customers=[{"customer_id":f"EC{n:04d}","segment":r.choice(["New","Regular","Premium"]),"region":r.choice(REGIONS)} for n in range(1,501)]
    products=[]
    for n in range(1,61):
        cat=CATEGORIES[(n-1)%len(CATEGORIES)]
        products.append({"product_id":f"P{n:03d}","product_name":f"{cat} Product {n:02d}","category":cat,"unit_price_inr":round(r.uniform(199,7999),2)})
    raw=[]; start=datetime(2025,1,1)
    for inv in range(1,1201):
        when=start+timedelta(days=r.randrange(365),hours=r.randrange(24),minutes=r.randrange(60))
        invoice=f"INV{inv:06d}" if r.random()>=.045 else f"CINV{inv:06d}"
        customer=r.choice(customers)["customer_id"]; channel=r.choice(CHANNELS); region=r.choice(REGIONS)
        for line_no,product in enumerate(r.sample(products,k=r.randint(1,4)),1):
            qty=r.randint(1,5); price=product["unit_price_inr"]*r.uniform(.88,1.12)
            raw.append({"line_id":f"{invoice}-{line_no:02d}","invoice_no":invoice,"invoice_date":when.isoformat(),
                "customer_id":customer,"product_id":product["product_id"],"product_name":product["product_name"],
                "category":product["category"],"quantity":qty,"unit_price_inr":round(price,2),
                "channel":channel,"region":region})
    # Deterministic quality issues make the cleaning trail demonstrable.
    raw += [dict(raw[i]) for i in r.sample(range(len(raw)),18)]
    for i in r.sample(range(len(raw)),22): raw[i]["customer_id"]=None
    for i in r.sample(range(len(raw)),9): raw[i]["quantity"]=-abs(raw[i]["quantity"])
    for i in r.sample(range(len(raw)),5): raw[i]["quantity"]=0
    for i in r.sample(range(len(raw)),4): raw[i]["unit_price_inr"]=-abs(raw[i]["unit_price_inr"])
    for i in r.sample(range(len(raw)),4): raw[i]["invoice_date"]="not-a-date"
    for i in r.sample(range(len(raw)),3): raw[i]["product_id"]="P999"
    return customers,products,raw

def main():
    DATA.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True)
    customers,products,raw=make_raw()
    product_ids={p["product_id"] for p in products}
    customer_ids={c["customer_id"] for c in customers}
    seen=set(); duplicates=cancelled=bad_dates=bad_qty=bad_prices=broken_products=0
    cleaned=[]
    for row in raw:
        if row["line_id"] in seen:
            duplicates+=1
            continue
        seen.add(row["line_id"])
        if row["invoice_no"].startswith("C"):
            cancelled+=1
            continue
        try: datetime.fromisoformat(row["invoice_date"])
        except Exception:
            bad_dates+=1
            continue
        if row["quantity"]<=0:
            bad_qty+=1
            continue
        if row["unit_price_inr"]<0:
            bad_prices+=1
            continue
        if row["product_id"] not in product_ids:
            broken_products+=1
            continue
        doc={k:v for k,v in row.items() if v is not None}
        doc["line_revenue_inr"]=round(doc["quantity"]*doc["unit_price_inr"],2)
        doc["invoice_month"]=doc["invoice_date"][:7]
        cleaned.append(doc)

    clean_line_ids=[x["line_id"] for x in cleaned]
    broken_customer_refs=sum(("customer_id" in x and x["customer_id"] not in customer_ids) for x in cleaned)
    broken_product_refs=sum(x["product_id"] not in product_ids for x in cleaned)
    invalid_dates_remaining=0
    for x in cleaned:
        try: datetime.fromisoformat(x["invoice_date"])
        except Exception: invalid_dates_remaining+=1

    for name,rows in [("customers.json",customers),("products.json",products),("raw_lines.json",raw)]:
        (DATA/name).write_text(json.dumps(rows,indent=2),encoding="utf-8")
    with (DATA/"sales_lines.jsonl").open("w",encoding="utf-8") as f:
        for row in cleaned:
            f.write(json.dumps(row,ensure_ascii=False)+"\n")
    with (DATA/"sales_lines.csv").open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=sorted({k for row in cleaned for k in row}))
        writer.writeheader(); writer.writerows(cleaned)

    report={
      "dataset":"Synthetic Indian e-commerce invoice-line dataset","seed":SEED,"synthetic":True,
      "source_raw_line_rows":len(raw),"exact_duplicate_rows_removed":duplicates,
      "cancelled_invoice_lines_excluded":cancelled,"invalid_date_rows_excluded":bad_dates,
      "non_positive_quantity_rows_excluded":bad_qty,"negative_price_rows_excluded":bad_prices,
      "broken_product_reference_rows_excluded":broken_products,
      "clean_sales_line_rows":len(cleaned),
      "sales_rows_missing_customer_id_retained":sum("customer_id" not in x for x in cleaned),
      "unique_customers":len(customers),"unique_products":len(products),
      "duplicate_clean_line_ids":len(clean_line_ids)-len(set(clean_line_ids)),
      "broken_customer_references_remaining":broken_customer_refs,
      "broken_product_references_remaining":broken_product_refs,
      "invalid_dates_remaining":invalid_dates_remaining,
      "clean_sales_revenue_inr":round(sum(x["line_revenue_inr"] for x in cleaned),2),
      "validation_passed":all(x["quantity"]>0 and x["unit_price_inr"]>=0 for x in cleaned)
        and len(clean_line_ids)==len(set(clean_line_ids)) and broken_customer_refs==0
        and broken_product_refs==0 and invalid_dates_remaining==0
    }
    (OUT/"quality_report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps(report,indent=2))

if __name__=="__main__": main()
