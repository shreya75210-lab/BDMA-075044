#!/usr/bin/env python3
"""Generate the clean dataset if needed and independently calculate BP1/BP2 results."""
from __future__ import annotations
import json, runpy
from pathlib import Path
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"; OUT=ROOT/"outputs"

def main():
    if not (DATA/"sales_lines.jsonl").exists():
        runpy.run_path(str(ROOT/"src"/"generate_data.py"))["main"]()
    rows=[json.loads(x) for x in (DATA/"sales_lines.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    customers=defaultdict(lambda:{"invoices":set(),"revenue":0.0,"units":0})
    products=defaultdict(lambda:{"name":"","category":"","invoices":set(),"revenue":0.0,"units":0})
    categories=defaultdict(lambda:{"invoices":set(),"revenue":0.0,"units":0})
    months=defaultdict(lambda:{"invoices":set(),"revenue":0.0,"units":0})
    for x in rows:
        if "customer_id" in x:
            v=customers[x["customer_id"]]
            v["invoices"].add(x["invoice_no"]); v["revenue"]+=x["line_revenue_inr"]; v["units"]+=x["quantity"]
        v=products[x["product_id"]]
        v["name"]=x["product_name"]; v["category"]=x["category"]
        v["invoices"].add(x["invoice_no"]); v["revenue"]+=x["line_revenue_inr"]; v["units"]+=x["quantity"]
        for collection,key in [(categories,x["category"]),(months,x["invoice_month"])]:
            v=collection[key]; v["invoices"].add(x["invoice_no"]); v["revenue"]+=x["line_revenue_inr"]; v["units"]+=x["quantity"]

    customer_rows=[{"customer_id":key,"distinct_invoices":len(v["invoices"]),"revenue_inr":round(v["revenue"],2),"units":v["units"]} for key,v in customers.items()]
    customer_rows.sort(key=lambda x:(x["revenue_inr"],x["distinct_invoices"]),reverse=True)
    repeat=[x for x in customer_rows if x["distinct_invoices"]>=2]
    product_rows=[{"product_id":key,"product_name":v["name"],"category":v["category"],"distinct_invoices":len(v["invoices"]),"units_sold":v["units"],"revenue_inr":round(v["revenue"],2)} for key,v in products.items()]
    product_rows.sort(key=lambda x:x["revenue_inr"],reverse=True)
    total=sum(x["line_revenue_inr"] for x in rows)
    category_rows=[]
    for key,v in categories.items():
        amount=round(v["revenue"],2)
        category_rows.append({"category":key,"distinct_invoices":len(v["invoices"]),"units_sold":v["units"],"revenue_inr":amount,"revenue_share_pct":round(amount/total*100,2) if total else 0})
    category_rows.sort(key=lambda x:x["revenue_inr"],reverse=True)
    month_rows=[{"month":key,"distinct_invoices":len(v["invoices"]),"units_sold":v["units"],"revenue_inr":round(v["revenue"],2)} for key,v in sorted(months.items())]
    result={
      "dataset":"Synthetic Indian e-commerce invoice lines",
      "clean_sales_line_rows":len(rows),"distinct_clean_invoices":len({x["invoice_no"] for x in rows}),
      "total_sales_revenue_inr":round(total,2),"customer_level_population":len(customer_rows),
      "repeat_customers_2plus_invoices":len(repeat),
      "repeat_customer_share_pct":round(len(repeat)/len(customer_rows)*100,2) if customer_rows else 0,
      "top_customer_revenue_share_pct":round(customer_rows[0]["revenue_inr"]/total*100,2) if customer_rows and total else 0,
      "top_10_customer_revenue_share_pct":round(sum(x["revenue_inr"] for x in customer_rows[:10])/total*100,2) if total else 0,
      "top_10_customers":customer_rows[:10],"top_15_products":product_rows[:15],
      "category_performance":category_rows,
      "peak_revenue_month":max(month_rows,key=lambda x:x["revenue_inr"]) if month_rows else None,
      "monthly_performance":month_rows,
      "metric_definitions":{"invoice_frequency":"distinct invoice_no per customer","sales_value":"sum(quantity * unit_price_inr)","repeat_customer":"at least two distinct invoice numbers","unit":"INR"},
      "interpretation_guardrails":["Synthetic records do not represent a real retailer.","Sales value is not profit; product costs are not present.","No causal effect of retention or merchandising actions is established."]
    }
    (OUT/"analysis_results.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps({"clean_sales_line_rows":len(rows),"distinct_clean_invoices":result["distinct_clean_invoices"],
        "total_sales_revenue_inr":round(total,2),"customer_level_population":len(customer_rows),
        "repeat_customers":len(repeat),"repeat_share_pct":result["repeat_customer_share_pct"],
        "top_customer":customer_rows[0] if customer_rows else None,"top_product":product_rows[0] if product_rows else None,
        "peak_month":result["peak_revenue_month"]},indent=2))

if __name__=="__main__": main()
