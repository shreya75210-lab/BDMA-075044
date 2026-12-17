# Assignment 1 — MongoDB Basics & Data Preparation

**Marks:** 15 · **Format:** Individual  
**Student:** Shreya Khandelwal · **Roll number:** 075044

## Domain and dataset

This assignment models a small **campus bookstore**. The dataset is synthetic and is generated reproducibly by `src/generate_data.py` using seed `75044`. One document in `orders` represents one customer order; order lines are embedded because they are normally read with the parent order. Customer and product entities are separate collections and are referenced by identifiers to avoid repeating descriptive master data on every order.

Synthetic records are not real customer or transaction observations. The generator and its rules are included in this repository.

## Data model

- `customers`: one document per customer, keyed by `customer_id`.
- `products`: one document per product, keyed by `product_id`.
- `orders`: one document per order, keyed by `order_id`; contains a customer reference and embedded line items with product references, quantity and historical unit price.

This hybrid model keeps customer/product master data in one place while embedding bounded line items that are commonly retrieved with the order.

## Deliverables

| Deliverable | Location |
|---|---|
| Reproducible generator | `src/generate_data.py` |
| MongoDB validation and query script | `mongosh/assignment1.js` |
| Field dictionary and modelling rationale | `docs/data_dictionary.md` |
| Validation evidence | `docs/validation_log.md` |
| Generated sample data | `data/*.json` (created by the generator) |
| Generator validation summary | `outputs/generator_validation.json` |

## Setup

Requires Python 3.10+ and MongoDB Community Server or MongoDB Atlas.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r assignment1/requirements.txt
python assignment1/src/generate_data.py
```

Import the generated files from the repository root:

```bash
mongoimport --db bdma_a1 --collection customers --file assignment1/data/customers.json --jsonArray
mongoimport --db bdma_a1 --collection products --file assignment1/data/products.json --jsonArray
mongoimport --db bdma_a1 --collection orders --file assignment1/data/orders.json --jsonArray
```

Run MongoDB checks and queries:

```bash
mongosh "mongodb://localhost:27017/bdma_a1" assignment1/mongosh/assignment1.js
```

For Atlas, use your own connection string locally. Never place it in this repository.

## Cleaning and validation

The generator produces controlled data with documented fields and allowed values. The MongoDB script checks duplicate identifiers, required fields, numeric ranges, allowed categories/statuses, broken references and order-total reconciliation. The Python-generated validation summary checks the files before import. Record the actual terminal output and any corrective action in `docs/validation_log.md`. Do not claim that defects were found or fixed unless executed checks demonstrate that.

## Query coverage

The script demonstrates unique indexes, filters, projections, sorting, counts, grouped summaries, relationship-aware lookups and aggregation. Each query has a comment describing its business meaning.

## Before submission

1. Regenerate data and confirm that the printed row counts match the JSON files.
2. Import all three collections into your MongoDB database.
3. Execute the MongoDB script and inspect every output.
4. Save screenshots from your own mongosh/Compass session under `assignment1/outputs/screenshots/`.
5. Replace the run-specific placeholders in `docs/validation_log.md` with actual MongoDB results.
6. Be ready to explain embedding vs referencing, keys, missing values, validation and each query.

## AI disclosure

An AI assistant was used to help draft the initial structure, generator, documentation and query examples. The student must run, inspect, adapt and understand the final work and verify all reported results before submission.
