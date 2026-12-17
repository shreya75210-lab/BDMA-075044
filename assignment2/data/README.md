# Assignment 2 Data

This is a second, independent, reproducible synthetic Indian e-commerce dataset (not the campus-bookstore dataset used in Assignment 1). From repository root run python assignment2/src/generate_data.py.

The script writes customer and product dimensions, raw source invoice lines and a cleaned JSON Lines/CSV sales collection. Seed 75210. Synthetic quality issues are deliberately injected and counted: exact duplicates, cancellations, return/zero-quantity lines, invalid dates/prices and a small number of broken product references. The cleaning rules and before/after evidence are recorded in outputs/quality_report.json. Missing customer identifiers are retained for product-level analysis but excluded from customer-level analysis.

No real business or personal data is included. All values are clearly labelled synthetic.
