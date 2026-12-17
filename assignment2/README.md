# Assignment 2 — Two Business Problems, Analysed With Queries

**Marks:** 15 · **Format:** Individual  
**Student:** Shreya Khandelwal · **Roll number:** 075044

## Dataset

A reproducible, synthetic Indian e-commerce invoice-line dataset generated with seed 75210. This differs from Assignment 1's campus bookstore domain. The generated dataset is transparent and contains no real customer data. It includes 500 customer master records, 60 products and 1,200 generated invoice numbers. One record is one SKU line within an invoice, not a complete order.

Run from repository root:

    python assignment2/src/generate_data.py
    python assignment2/src/analyse_data.py

This creates raw data, customer/product dimensions, cleaned JSON Lines, a quality report and independent analysis results.

## Business problems

### BP1 — Customer repeat-purchase and revenue concentration
**Stakeholder:** CRM manager. **Decision:** identify customers for retention attention based on distinct invoice frequency and sales value. The pipeline groups line items by customer and uses addToSet on invoice number; it does not mistake line count for order count. Missing customer IDs are excluded from BP1 only.

### BP2 — Product/category and monthly sales contribution
**Stakeholder:** Merchandising/inventory manager. **Decision:** prioritise SKUs/categories and review monthly sales patterns. Metrics are units, distinct invoices and sales value in INR. Missing customer IDs do not prevent product-level analysis. Sales value is not profit because cost data is unavailable.

## Data-quality and cleaning evidence
The generator intentionally injects documented teaching-quality issues. It removes exact duplicate line IDs, cancellation invoices, invalid dates, non-positive quantities, negative prices and lines with product IDs absent from the catalogue. Missing customer IDs are retained for sales totals but excluded from customer-level calculations. outputs/quality_report.json gives actual before/after counts and post-cleaning checks.

## MongoDB setup

Requires Python 3.10+, MongoDB 7.0+, mongoimport and mongosh. From repository root:

    python assignment2/src/generate_data.py
    python assignment2/src/analyse_data.py
    mongoimport --db bdma_a2 --collection customers --file assignment2/data/customers.json --jsonArray
    mongoimport --db bdma_a2 --collection products --file assignment2/data/products.json --jsonArray
    mongoimport --db bdma_a2 --collection sales_lines --file assignment2/data/sales_lines.jsonl
    mongosh "mongodb://localhost:27017/bdma_a2" assignment2/mongosh/assignment2.js

Never commit a connection string or other credentials.

## Results

The deterministic cleaning process produces 2,847 clean sales invoice lines across 1,151 distinct invoices, with total sales value of ₹31,586,676.09. The customer-level population is 452 buyers; 322 (71.24%) have at least two distinct invoices. Top customer EC0455 has 8 invoices and ₹331,642.71 sales value. Kitchen is the leading category at ₹6,447,930.25 (20.41%); the top SKU is Kitchen Product 36 (P036) at ₹1,219,349.54. The peak month in the synthetic year is July 2025 at ₹3,151,573.23.

See docs/business_problems.md for stakeholder framing, results, recommendations, query stage explanations and limitations. Actual query results are captured in outputs/mongosh_results.txt by the MongoDB 7.0 GitHub Actions validation workflow.

## Limitations

The dataset is synthetic and is not evidence about a real retailer. Sales value is a revenue proxy, not gross profit. No causal claims are made. Customer repeat behaviour and monthly peaks are characteristics of a fixed-seed teaching generator, not market benchmarks.

## AI disclosure

An AI assistant helped draft the generator, cleaning logic, queries and initial report text. The student must review the work, run and explain it, and remain answerable for each metric and business recommendation.
