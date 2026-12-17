#!/usr/bin/env python3
"""Generate deterministic synthetic campus-bookstore records."""
from __future__ import annotations
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

SEED = 75044
OUT = Path(__file__).resolve().parents[1] / "data"


def build():
    rng = random.Random(SEED)
    categories = ["Management", "Economics", "Technology", "Literature", "Design"]
    products = [
        {
            "product_id": f"BK{i:03d}",
            "title": f"{categories[(i - 1) % 5]} Study Book {i:02d}",
            "category": categories[(i - 1) % 5],
            "unit_price": round(rng.uniform(180, 1250), 2),
            "active": True,
        }
        for i in range(1, 16)
    ]
    customers = []
    for i in range(1, 61):
        joined = datetime(2024, 1, 1, tzinfo=timezone.utc) + timedelta(days=rng.randrange(650))
        customers.append({
            "customer_id": f"CUS{i:04d}",
            "segment": rng.choice(["Undergraduate", "Postgraduate", "Faculty", "Staff"]),
            "campus_zone": rng.choice(["North", "South", "Central", "Hostel"]),
            "joined_at": joined.isoformat(),
        })

    orders = []
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    statuses = ["Completed", "Cancelled", "Returned", "Pending"]
    for i in range(1, 301):
        customer = rng.choice(customers)
        order_date = start + timedelta(days=rng.randrange(365), hours=rng.randrange(24))
        chosen = rng.sample(products, k=rng.randint(1, 4))
        items = [{
            "product_id": product["product_id"],
            "quantity": rng.randint(1, 3),
            "unit_price": product["unit_price"],
        } for product in chosen]
        status = rng.choices(statuses, weights=[78, 10, 7, 5])[0]
        order = {
            "order_id": f"ORD{i:05d}",
            "customer_id": customer["customer_id"],
            "ordered_at": order_date.isoformat(),
            "status": status,
            "channel": rng.choice(["Campus Counter", "Website", "Mobile App"]),
            "items": items,
        }
        if status in {"Completed", "Pending"}:
            order["order_total"] = round(sum(x["quantity"] * x["unit_price"] for x in items), 2)
        orders.append(order)
    return customers, products, orders


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    customers, products, orders = build()
    for name, data in [
        ("customers.json", customers),
        ("products.json", products),
        ("orders.json", orders),
    ]:
        (OUT / name).write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(
        "Synthetic rows written: "
        f"customers={len(customers)}, products={len(products)}, "
        f"orders={len(orders)}; seed={SEED}"
    )


if __name__ == "__main__":
    main()
