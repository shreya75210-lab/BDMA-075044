# Assignment 1 — Data Dictionary and Relationship Design

## Dataset scope

Synthetic campus-bookstore activity: 300 orders, 60 customers and 15 products. Generator seed: 75044. One order document represents one placed order. This is controlled teaching data, not observed customer behaviour.

## Relationships

```text
customers (1) <------ (many) orders
                         |
                         | items[] contains product_id
                         v
                      products
```

| Collection | Key | Purpose | Relationship |
|---|---|---|---|
| customers | customer_id | Customer segment and campus zone | Referenced by orders.customer_id |
| products | product_id | Product catalogue and list price | Referenced by orders.items[].product_id |
| orders | order_id | Order header, status, channel and lines | Embeds line facts and references customers/products |

**References:** Customer and product master data is maintained once and may change independently.  
**Embedding:** Order lines have bounded size and are normally read with the order. Their quantity and unit price are historical transaction facts.

## Field dictionary

### customers
| Field | Type | Meaning / allowed values | Missing? |
|---|---|---|---|
| customer_id | string | Unique ID, CUS + four digits | No |
| segment | string | Undergraduate, Postgraduate, Faculty, Staff | No |
| campus_zone | string | North, South, Central, Hostel | No |
| joined_at | ISO-8601 string | UTC timestamp | No |

### products
| Field | Type | Meaning / allowed values | Missing? |
|---|---|---|---|
| product_id | string | Unique ID, BK + three digits | No |
| title | string | Synthetic product title | No |
| category | string | Management, Economics, Technology, Literature, Design | No |
| unit_price | number | INR, greater than zero | No |
| active | boolean | Whether product is active | No |

### orders
| Field | Type | Meaning / allowed values | Missing? |
|---|---|---|---|
| order_id | string | Unique order ID, ORD + five digits | No |
| customer_id | string | Reference to customers.customer_id | No |
| ordered_at | ISO-8601 string | UTC timestamp | No |
| status | string | Completed, Cancelled, Returned, Pending | No |
| channel | string | Campus Counter, Website, Mobile App | No |
| items | array of objects | At least one line item | No |
| items[].product_id | string | Reference to products.product_id | No |
| items[].quantity | integer | Units ordered, 1–3 | No |
| items[].unit_price | number | Historical unit price, INR | No |
| order_total | number | Sum of line extensions for Completed/Pending | Conditional |

Missing `order_total` on Cancelled and Returned orders is intentional: it represents no retained order value in this teaching data, not a zero-valued completed sale.
