# Assignment 1 Data

Run python assignment1/src/generate_data.py from the repository root. The generator writes raw source copies (*_raw.json) and cleaned import collections (customers.json, products.json, orders.json) using fixed seed 75044.

The dataset has 60 customers, 15 products and 300 source orders before cleaning. It deliberately contains documented data-quality cases: one duplicate per entity collection, category spelling variants, one missing customer segment, one invalid product price, one invalid date, one broken customer reference and one zero-quantity order line. The generator cleans these cases and writes actual before/after counts to assignment1/outputs/generator_validation.json.

All data is synthetic; no real customer or student information is used.