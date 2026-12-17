// Assignment 2 — UCI Online Retail
// Import after running src/prepare_data.py:
// mongoimport --db bdma_a2 --collection retail_lines --file assignment2/data/retail_lines.jsonl
// Run: mongosh "mongodb://localhost:27017/bdma_a2" assignment2/mongosh/assignment2.js

const lines = db.getCollection("retail_lines");
lines.createIndex({ invoice_no: 1 });
lines.createIndex({ customer_id: 1, invoice_date: 1 });
lines.createIndex({ stock_code: 1, invoice_month: 1 });

print("\n=== SOURCE RECONCILIATION ===");
printjson({
  imported_sales_lines: lines.countDocuments({}),
  lines_with_customer_id: lines.countDocuments({ customer_id: { $exists: true } }),
  lines_without_customer_id: lines.countDocuments({ customer_id: { $exists: false } }),
  total_line_revenue_gbp: lines.aggregate([
    { $group: { _id: null, revenue: { $sum: "$line_revenue" } } },
    { $project: { _id: 0, revenue: { $round: ["$revenue", 2] } } }
  ]).toArray()
});

// BP1: Customer repeat-purchasing and revenue concentration.
// Invoice-line rows are grouped by customer; $addToSet counts distinct orders.
print("\n=== BP1: CUSTOMER FREQUENCY & REVENUE ===");
const bp1 = lines.aggregate([
  { $match: { customer_id: { $exists: true }, line_revenue: { $gte: 0 } } },
  { $group: {
    _id: "$customer_id",
    invoice_ids: { $addToSet: "$invoice_no" },
    total_revenue: { $sum: "$line_revenue" },
    units: { $sum: "$quantity" }
  } },
  { $project: {
    _id: 0, customer_id: "$_id",
    distinct_invoices: { $size: "$invoice_ids" },
    total_revenue: { $round: ["$total_revenue", 2] },
    units: 1
  } },
  { $sort: { total_revenue: -1 } }
]);
print("Top ten customers by sales value:");
printjson(bp1.limit(10).toArray());

print("One-time versus repeat customer segments:");
printjson(lines.aggregate([
  { $match: { customer_id: { $exists: true }, line_revenue: { $gte: 0 } } },
  { $group: {
    _id: "$customer_id",
    invoices: { $addToSet: "$invoice_no" },
    revenue: { $sum: "$line_revenue" }
  } },
  { $project: { invoice_count: { $size: "$invoices" }, revenue: 1 } },
  { $group: {
    _id: { $cond: [{ $gte: ["$invoice_count", 2] }, "Repeat (2+ invoices)", "One-time (1 invoice)"] },
    customers: { $sum: 1 }, revenue: { $sum: "$revenue" }
  } },
  { $project: { _id: 0, segment: "$_id", customers: 1, revenue: { $round: ["$revenue", 2] } } },
  { $sort: { revenue: -1 } }
]).toArray());

// BP2: Product performance. Sales value is not profit/margin.
print("\n=== BP2: PRODUCT SALES PERFORMANCE ===");
printjson(lines.aggregate([
  { $match: { quantity: { $gt: 0 }, unit_price: { $gte: 0 }, line_revenue: { $gte: 0 } } },
  { $group: {
    _id: "$stock_code",
    description: { $first: "$description" },
    units_sold: { $sum: "$quantity" },
    line_count: { $sum: 1 },
    invoice_ids: { $addToSet: "$invoice_no" },
    revenue: { $sum: "$line_revenue" }
  } },
  { $project: {
    _id: 0, stock_code: "$_id", description: 1, units_sold: 1,
    line_count: 1, distinct_invoices: { $size: "$invoice_ids" },
    revenue: { $round: ["$revenue", 2] }
  } },
  { $sort: { revenue: -1 } },
  { $limit: 15 }
]).toArray());

print("\n=== BP2: MONTHLY SALES TREND ===");
printjson(lines.aggregate([
  { $group: {
    _id: "$invoice_month",
    invoice_ids: { $addToSet: "$invoice_no" },
    units_sold: { $sum: "$quantity" },
    revenue: { $sum: "$line_revenue" }
  } },
  { $project: {
    _id: 0, month: "$_id", invoices: { $size: "$invoice_ids" },
    units_sold: 1, revenue: { $round: ["$revenue", 2] }
  } },
  { $sort: { month: 1 } }
]).toArray());

print("\n=== END ASSIGNMENT 2 ===");
