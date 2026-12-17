# Assignment 1 — Cleaning and Validation Log

The generator contains controlled, documented quality cases so the cleaning process is visible and reproducible. The source copies are retained as customers_raw.json, products_raw.json and orders_raw.json. Cleaned import data is written to customers.json, products.json and orders.json.

| Issue introduced in raw data | Cleaning action | Recorded evidence |
|---|---|---|
| Duplicate customer, product and order records | Keep the first record for each business identifier | One duplicate removed from each collection |
| Customer segment spelling variant | Normalise “Post graduate” to “Postgraduate” | One segment value normalised |
| Customer campus-zone variant | Normalise “northern” to “North” | One campus-zone value normalised |
| Missing customer segment | Fill explicit “Unknown” label | One value filled |
| Product category alias | Normalise “Econ” to “Economics” | One alias normalised |
| Invalid product price | Restore canonical seeded catalogue price for that product ID | One price corrected |
| Unparseable order date | Exclude the order because its chronology cannot be trusted | One order excluded |
| Broken customer reference | Exclude the order because the referenced customer does not exist | One order excluded |
| Zero-quantity order line | Remove invalid line; exclude order if no valid lines remain | One line and one now-empty order excluded |
| Lowercase sales channel | Normalise “website” to “Website” | One channel value normalised |

## Before/after counts

| Entity | Raw | Clean |
|---|---:|---:|
| Customers | 61 | 60 |
| Products | 16 | 15 |
| Orders | 301 | 297 |

The generator's validation JSON reports zero remaining duplicate keys, missing required order fields, broken customer/product references, invalid quantities/prices and order-total mismatches. It records the segment and campus-zone normalisations as separate counts. MongoDB-side checks are separately executed through the GitHub Actions workflow and recorded in outputs/mongosh_results.txt.

Do not claim MongoDB validation until the workflow transcript exists and has passed.
