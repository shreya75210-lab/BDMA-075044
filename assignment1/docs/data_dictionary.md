# Assignment 1 — Data Dictionary and Relationship Design

## Dataset scope
A reproducible synthetic campus bookstore dataset with 60 customers, 15 products and 297 cleaned orders. One orders document represents one order. Generator seed: 75044. Raw source rows and cleaning transformations are retained. These are illustrative records, not observed customer behaviour.

## Relationship model

    customers (1) <---- (many) orders
                               |
                               +---- items[].product_id ----> products

| Entity | Key | Fields | Relationship |
|---|---|---|---|
| customers | customer_id | segment, campus_zone, joined_at | One customer can place many orders |
| products | product_id | title, category, unit_price, active | Referenced from embedded order lines |
| orders | order_id | customer_id, ordered_at, status, channel, items[], order_total | References one customer; embeds bounded order lines |

Customer and product master data is referenced to avoid duplication and allow independent updates. Order lines are embedded because they are bounded and normally read with their parent order. Unit price is embedded as a historical transaction fact.

## Field dictionary

### customers
| Field | Type | Meaning / allowed values | Missing? |
|---|---|---|---|
| customer_id | string | Unique CUS + four digits | No |
| segment | string | Undergraduate, Postgraduate, Faculty, Staff, Unknown | No after cleaning |
| campus_zone | string | North, South, Central, Hostel | No |
| joined_at | ISO-8601 string | UTC signup timestamp | No |

### products
| Field | Type | Meaning / allowed values | Missing? |
|---|---|---|---|
| product_id | string | Unique BK + three digits | No |
| title | string | Synthetic product title | No |
| category | string | Management, Economics, Technology, Literature, Design | No |
| unit_price | number | Price in INR, greater than zero | No |
| active | boolean | Catalogue activity indicator | No |

### orders
| Field | Type | Meaning / allowed values | Missing? |
|---|---|---|---|
| order_id | string | Unique ORD + five digits | No |
| customer_id | string | Reference to customers.customer_id | No |
| ordered_at | ISO-8601 string | UTC timestamp | No |
| status | string | Completed, Cancelled, Returned, Pending | No |
| channel | string | Campus Counter, Website, Mobile App | No |
| items | array | One or more embedded line objects | No |
| items[].product_id | string | Reference to products.product_id | No |
| items[].quantity | integer | Positive whole units | No |
| items[].unit_price | number | Historical unit price in INR | No |
| order_total | number | Sum(quantity × unit_price), present for Completed/Pending | Conditional |

A missing order_total on Cancelled/Returned orders means no retained order value in this teaching dataset; it is not a zero-valued completed transaction.
