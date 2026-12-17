# Assignment 1 — MongoDB Basics & Data Preparation

**Marks:** 15 · **Format:** Individual  
**Student:** Shreya Khandelwal · **Roll number:** 075044

## Domain and dataset

The domain is a campus bookstore. The reproducible dataset is synthetic, created with seed 75044. It contains 60 customers, 15 products and 300 initial orders. One document in the orders collection represents one order. The generator produces raw source copies and cleaned import collections. No real student/customer observations or personal data are used.

## Entity relationships and document design

- customers: one document per customer, keyed by customer_id.
- products: one document per product, keyed by product_id.
- orders: one document per order, keyed by order_id; references one customer and embeds line items containing product references, quantity and historical unit price.

Customer and product master records are referenced to avoid unnecessary duplication and allow independent updates. Order lines are embedded because their number per order is bounded and they are normally read with the parent order. Historical transaction prices are embedded so later catalogue price updates do not change old orders.

## Cleaning and validation

The generator includes controlled, disclosed data-quality cases: duplicate customer/product/order IDs, category spelling/case variants, one missing customer segment, an invalid product price, an unparseable order date, a broken customer reference, a zero-quantity line and a channel case variant. The reproducible cleaning process removes duplicates, normalises documented labels, fills the missing segment as Unknown, restores the product price from the generator's canonical catalogue record, excludes the date/reference-invalid orders and removes the invalid line. Every count is recorded in outputs/generator_validation.json; MongoDB-side validation is separately run by the repository CI workflow.

## Setup and import

Requires Python 3.10+ and MongoDB 7.0+ (mongoimport, mongosh). From repository root:

    python assignment1/src/generate_data.py
    python assignment1/src/analyse_data.py
    mongoimport --drop --db bdma_a1 --collection customers --file assignment1/data/customers.json --jsonArray
    mongoimport --drop --db bdma_a1 --collection products --file assignment1/data/products.json --jsonArray
    mongoimport --drop --db bdma_a1 --collection orders --file assignment1/data/orders.json --jsonArray
    mongosh "mongodb://localhost:27017/bdma_a1" assignment1/mongosh/assignment1.js

Use your own Atlas connection string locally if required; never commit credentials.

## Query coverage

The MongoDB script creates unique and compound indexes; counts documents; checks duplicate keys, required fields, numeric domains and broken references; reconciles embedded order totals; and demonstrates filters, projections, sorting, counts, grouping, lookup, unwind and multi-stage aggregation. It explains the purpose of each query in comments.

## Outputs and interpretation

- outputs/generator_validation.json: actual pre-import validation counts.
- outputs/analysis_results.json: reproducible independent reference summaries for interpreting query results.
- docs/query_findings.md: results, business interpretation and limitations.
- outputs/mongosh_results.txt: actual MongoDB output produced by the GitHub Actions MongoDB 7.0 integration run.

The cleaned dataset has 297 orders and 740 order lines. There are 240 completed orders with a combined completed-order value of ₹893,984.08. The top product by completed-order sales is Economics Study Book 07 (BK007), with 106 units and ₹131,118.82. These are synthetic illustrative results, not observations from an actual bookstore.

## AI disclosure

An AI assistant helped draft the generator, cleaning logic, MongoDB queries and report structure. The student is responsible for reviewing the work, verifying all outputs and being able to explain every modelling choice and query.