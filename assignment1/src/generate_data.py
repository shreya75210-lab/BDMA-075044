#!/usr/bin/env python3
"""Generate, clean and validate a deterministic synthetic campus bookstore dataset."""
from __future__ import annotations
import json, random
from datetime import datetime, timedelta, timezone
from pathlib import Path

SEED=75044
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"
OUT=ROOT/"outputs"

def build():
    rng=random.Random(SEED)
    cats=["Management","Economics","Technology","Literature","Design"]
    products=[{"product_id":f"BK{i:03d}","title":f"{cats[(i-1)%5]} Study Book {i:02d}",
        "category":cats[(i-1)%5],"unit_price":round(rng.uniform(180,1250),2),"active":True}
        for i in range(1,16)]
    customers=[]
    for i in range(1,61):
        joined=datetime(2024,1,1,tzinfo=timezone.utc)+timedelta(days=rng.randrange(650))
        customers.append({"customer_id":f"CUS{i:04d}","segment":rng.choice(["Undergraduate","Postgraduate","Faculty","Staff"]),
            "campus_zone":rng.choice(["North","South","Central","Hostel"]),"joined_at":joined.isoformat()})
    orders=[]; start=datetime(2025,1,1,tzinfo=timezone.utc)
    statuses=["Completed","Cancelled","Returned","Pending"]
    for i in range(1,301):
        customer=rng.choice(customers); when=start+timedelta(days=rng.randrange(365),hours=rng.randrange(24))
        chosen=rng.sample(products,k=rng.randint(1,4))
        items=[{"product_id":p["product_id"],"quantity":rng.randint(1,3),"unit_price":p["unit_price"]} for p in chosen]
        status=rng.choices(statuses,weights=[78,10,7,5])[0]
        order={"order_id":f"ORD{i:05d}","customer_id":customer["customer_id"],"ordered_at":when.isoformat(),
            "status":status,"channel":rng.choice(["Campus Counter","Website","Mobile App"]),"items":items}
        if status in {"Completed","Pending"}: order["order_total"]=round(sum(x["quantity"]*x["unit_price"] for x in items),2)
        orders.append(order)
    return customers,products,orders

def validate(customers,products,orders):
    cids=[x["customer_id"] for x in customers]; pids=[x["product_id"] for x in products]; oids=[x["order_id"] for x in orders]
    cset=set(cids); pset=set(pids)
    broken_c=sum(o["customer_id"] not in cset for o in orders)
    broken_p=sum(i["product_id"] not in pset for o in orders for i in o["items"])
    missing=sum(not all(k in o for k in ["order_id","customer_id","ordered_at","status","channel","items"]) for o in orders)
    bad_qty=sum(i["quantity"]<=0 or not isinstance(i["quantity"],int) for o in orders for i in o["items"])
    bad_price=sum(i["unit_price"]<=0 for o in orders for i in o["items"])+sum(p["unit_price"]<=0 for p in products)
    mismatches=sum(abs(round(sum(i["quantity"]*i["unit_price"] for i in o["items"]),2)-o["order_total"])>.01
                   for o in orders if "order_total" in o)
    return {"duplicate_customer_ids":len(cids)-len(set(cids)),"duplicate_product_ids":len(pids)-len(set(pids)),
        "duplicate_order_ids":len(oids)-len(set(oids)),"orders_missing_required_fields":missing,
        "orders_with_broken_customer_reference":broken_c,"order_lines_with_broken_product_reference":broken_p,
        "invalid_quantities":bad_qty,"invalid_product_or_line_prices":bad_price,"order_total_mismatches":int(mismatches),
        "validation_passed":all(x==0 for x in [len(cids)-len(set(cids)),len(pids)-len(set(pids)),len(oids)-len(set(oids)),missing,broken_c,broken_p,bad_qty,bad_price,mismatches])}

def main():
    DATA.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True)
    customers,products,orders=build()
    canonical={p["product_id"]:p["unit_price"] for p in products}
    raw_c=[dict(x) for x in customers]; raw_p=[dict(x) for x in products]; raw_o=json.loads(json.dumps(orders))
    raw_c += [dict(raw_c[0])]; raw_p += [dict(raw_p[0])]; raw_o += [json.loads(json.dumps(raw_o[0]))]
    raw_c[1]["segment"]="Post graduate"; raw_c[2]["campus_zone"]="northern"; raw_c[3]["segment"]=None
    raw_p[1]["category"]="Econ"; raw_p[2]["unit_price"]=-abs(raw_p[2]["unit_price"])
    raw_o[5]["channel"]="website"; raw_o[7]["ordered_at"]="not-a-date"; raw_o[8]["customer_id"]="CUS9999"; raw_o[9]["items"][0]["quantity"]=0

    def dedupe(rows,key):
        seen=set(); out=[]; count=0
        for x in rows:
            if x[key] in seen: count+=1; continue
            seen.add(x[key]); out.append(dict(x))
        return out,count
    clean_c,dup_c=dedupe(raw_c,"customer_id"); clean_p,dup_p=dedupe(raw_p,"product_id"); clean_o,dup_o=dedupe(raw_o,"order_id")
    for c in clean_c:
        if not c["segment"]: c["segment"]="Unknown"
        if c["segment"]=="Post graduate": c["segment"]="Postgraduate"
        if c["campus_zone"].lower()=="northern": c["campus_zone"]="North"
    price_fixes=0
    for p in clean_p:
        if p["category"]=="Econ": p["category"]="Economics"
        if p["unit_price"]<=0: p["unit_price"]=canonical[p["product_id"]]; price_fixes+=1
    cset={x["customer_id"] for x in clean_c}; pset={x["product_id"] for x in clean_p}
    bad_dates=bad_refs=bad_lines=empty_orders=channel_fixes=0; final=[]
    for o in clean_o:
        try: datetime.fromisoformat(o["ordered_at"])
        except Exception: bad_dates+=1; continue
        if o["customer_id"] not in cset: bad_refs+=1; continue
        if o["channel"]=="website": o["channel"]="Website"; channel_fixes+=1
        valid=[]
        for line in o["items"]:
            if line["quantity"]<=0 or line["product_id"] not in pset: bad_lines+=1; continue
            valid.append(line)
        if not valid: empty_orders+=1; continue
        o["items"]=valid
        if "order_total" in o: o["order_total"]=round(sum(x["quantity"]*x["unit_price"] for x in valid),2)
        final.append(o)

    for name,rows in [("customers_raw.json",raw_c),("products_raw.json",raw_p),("orders_raw.json",raw_o),
                      ("customers.json",clean_c),("products.json",clean_p),("orders.json",final)]:
        (DATA/name).write_text(json.dumps(rows,indent=2),encoding="utf-8")
    checks=validate(clean_c,clean_p,final)
    checks.update({"synthetic_dataset":True,"seed":SEED,"raw_customers_count":len(raw_c),"raw_products_count":len(raw_p),
        "raw_orders_count":len(raw_o),"duplicate_customer_rows_removed":dup_c,"duplicate_product_rows_removed":dup_p,
        "duplicate_order_rows_removed":dup_o,"customer_segment_variants_normalized":1,"customer_campus_zone_variants_normalized":1,"missing_customer_segments_filled_unknown":1,
        "product_category_aliases_normalized":1,"invalid_product_prices_corrected_from_catalogue_seed":price_fixes,
        "invalid_dates_excluded":bad_dates,"broken_customer_orders_excluded":bad_refs,"invalid_order_lines_removed":bad_lines,
        "orders_removed_after_all_lines_invalid":empty_orders,"channel_case_variants_normalized":channel_fixes,
        "customers_count":len(clean_c),"products_count":len(clean_p),"orders_count":len(final),
        "order_line_count":sum(len(o["items"]) for o in final),"cleaning_actions_documented":True})
    (OUT/"generator_validation.json").write_text(json.dumps(checks,indent=2),encoding="utf-8")
    print(json.dumps(checks,indent=2))

if __name__=="__main__": main()
