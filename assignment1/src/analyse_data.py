#!/usr/bin/env python3
"""Create independent reference summaries from the cleaned Assignment 1 JSON."""
import json, runpy
from pathlib import Path
from collections import Counter, defaultdict
ROOT=Path(__file__).resolve().parents[1]; DATA=ROOT/"data"; OUT=ROOT/"outputs"
def main():
    if not (DATA/"orders.json").exists(): runpy.run_path(str(ROOT/"src"/"generate_data.py"))["main"]()
    customers=json.loads((DATA/"customers.json").read_text()); products=json.loads((DATA/"products.json").read_text()); orders=json.loads((DATA/"orders.json").read_text())
    status=Counter(o["status"] for o in orders); channel=Counter(o["channel"] for o in orders)
    sales=defaultdict(lambda:{"units":0,"sales_inr":0.0})
    for o in orders:
        if o["status"]=="Completed":
            for line in o["items"]:
                sales[line["product_id"]]["units"]+=line["quantity"]
                sales[line["product_id"]]["sales_inr"]+=line["quantity"]*line["unit_price"]
    pmap={p["product_id"]:p for p in products}
    top=[{"product_id":k,"title":pmap[k]["title"],"category":pmap[k]["category"],"units":v["units"],"sales_inr":round(v["sales_inr"],2)} for k,v in sales.items()]
    top.sort(key=lambda x:x["sales_inr"],reverse=True)
    completed=[o for o in orders if o["status"]=="Completed"]
    result={"dataset":"Synthetic campus bookstore","clean_counts":{"customers":len(customers),"products":len(products),"orders":len(orders),"order_lines":sum(len(o["items"]) for o in orders)},
        "status_breakdown":dict(status),"channel_breakdown":dict(channel),"completed_order_count":len(completed),
        "completed_order_value_inr":round(sum(o.get("order_total",0) for o in completed),2),
        "top_10_products_by_completed_sales":top[:10],
        "interpretation_guardrails":["The data is synthetic and illustrative, not observed campus commerce.","Only Completed orders are included in sales value.","Sales value is not profit because product cost is not modelled."]}
    (OUT/"analysis_results.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps(result,indent=2))
if __name__=="__main__": main()
