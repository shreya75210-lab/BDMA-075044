# Assignment 1 — Query Outputs and Interpretation

This summary is derived from the deterministic cleaned data and is independently reproducible with python assignment1/src/analyse_data.py. The MongoDB query script in mongosh/assignment1.js runs the same groupings after import; its actual transcript is stored in outputs/mongosh_results.txt by the repository validation workflow.

## Dataset and cleaning result

- Raw source: 61 customer documents, 16 product documents and 301 order documents (including introduced quality cases).
- Clean import: 60 customers, 15 products, 297 orders and 740 order lines.
- Duplicate customer/product/order rows removed: one per entity collection.
- Two customer category variants were normalised; one missing customer segment was filled as Unknown.
- One product category alias was normalised and one invalid price was restored from the deterministic product catalogue.
- One invalid-date order and one order with a broken customer reference were excluded.
- One invalid quantity line was removed; its order had no valid lines remaining and was also excluded.
- Final duplicate IDs, broken references, invalid quantities/prices and order total mismatches: all zero.

## Query results

### Q1 — Order status distribution

| Order status | Orders | Share of clean orders |
|---|---:|---:|
| Completed | 240 | 80.81% |
| Pending | 16 | 5.39% |
| Cancelled | 23 | 7.74% |
| Returned | 18 | 6.06% |

There are 240 completed orders out of 297 clean orders. Completion share is 80.81%. Cancelled, returned and pending records are kept as operational statuses; they are not treated as completed sales.

### Q2 — Orders by channel

| Channel | Orders |
|---|---:|
| Website | 114 |
| Campus Counter | 95 |
| Mobile App | 88 |

Website has the most recorded orders (114), but order count alone does not establish that it has the highest revenue or profitability.

### Q3 — Completed-order value and product performance

Completed order value totals ₹893,984.08. The top product by completed-order sales is Economics Study Book 07 (BK007), with 106 units and ₹131,118.82 sales value.

## Business interpretation

The output demonstrates how document filters and aggregation can turn an order collection into an operational summary: status mix, channel volume and product sales. In a real bookstore, the top-selling title would be a candidate for availability monitoring, and the channel split could guide service monitoring. Because these are synthetic records and no stock, cost or margin fields exist, these are example interpretations rather than real business decisions.

## Limitations

1. Synthetic fixed-seed data does not represent actual bookstore demand.
2. Sales value is not gross profit; product costs, discounts and fulfilment costs are not modelled.
3. Channel order volume is not channel conversion because sessions/visits are not available.
4. The sample is intentionally small for learning MongoDB modelling and query syntax.
