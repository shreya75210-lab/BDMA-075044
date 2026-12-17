# Assignment 1 Data

The campus-bookstore dataset is fully reproducible and synthetic. From the repository root, run:

```bash
python assignment1/src/generate_data.py
```

The generator creates:
- `customers.json` — 60 synthetic customer records
- `products.json` — 15 synthetic product records
- `orders.json` — 300 synthetic order records

All records are generated with seed `75044`. No real customer information is used. The JSON files are generated locally rather than committed as duplicate data artefacts; the source generator is the canonical reproducible dataset.
