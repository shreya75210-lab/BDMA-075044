// Assignment 1 — Campus bookstore
// Import collections first using the commands in assignment1/README.md.
// Run: mongosh "mongodb://localhost:27017/bdma_a1" assignment1/mongosh/assignment1.js
const customers = db.getCollection("customers");
const products = db.getCollection("products");
const orders = db.getCollection("orders");

print("\n=== COLLECTION COUNTS ===");
printjson({
  customers: customers.countDocuments({}),
  products: products.countDocuments({}),
  orders: orders.countDocuments({})
});

// Unique indexes enforce the chosen primary/business keys.
customers.createIndex({ customer_id: 1 }, { unique: true });
products.createIndex({ product_id: 1 }, { unique: true });
orders.createIndex({ order_id: 1 }, { unique: true });
orders.createIndex({ customer_id: 1, ordered_at: -1 });

function duplicateIds(coll, field) {
  return coll.aggregate([
    { $group: { _id: "$" + field, n: { $sum: 1 } } },
    { $match: { n: { $gt: 1 } } },
    { $count: "duplicate_keys" }
  ]).toArray();
}

print("\n=== DUPLICATE KEY CHECKS (empty array means none) ===");
printjson({
  customer: duplicateIds(customers, "customer_id"),
  product: duplicateIds(products, "product_id"),
  order: duplicateIds(orders, "order_id")
});

print("\n=== REQUIRED / DOMAIN CHECKS ===");
printjson({
  customers_missing_id: customers.countDocuments({ customer_id: { $exists: false } }),
  orders_missing_required: orders.countDocuments({
    $or: [
      { order_id: { $exists: false } }, { customer_id: { $exists: false } },
      { ordered_at: { $exists: false } }, { status: { $exists: false } },
      { items: { $not: { $type: "array" } } }
    ]
  }),
  invalid_product_prices: products.countDocuments({ unit_price: { $not: { $gt: 0 } } }),
  invalid_line_quantity: orders.countDocuments({ items: { $elemMatch: { quantity: { $not: { $gt: 0 } } } } }),
  invalid_status: orders.countDocuments({ status: { $nin: ["Completed", "Cancelled", "Returned", "Pending"] } })
});

print("\n=== BROKEN REFERENCES (empty arrays mean none) ===");
printjson({
  orders_without_customer: orders.aggregate([
    { $lookup: { from: "customers", localField: "customer_id", foreignField: "customer_id", as: "customer" } },
    { $match: { customer: { $size: 0 } } },
    { $count: "count" }
  ]).toArray(),
  lines_without_product: orders.aggregate([
    { $unwind: "$items" },
    { $lookup: { from: "products", localField: "items.product_id", foreignField: "product_id", as: "product" } },
    { $match: { product: { $size: 0 } } },
    { $count: "count" }
  ]).toArray()
});

print("\n=== ORDER TOTAL RECONCILIATION ===");
printjson(orders.aggregate([
  { $match: { order_total: { $exists: true } } },
  { $project: {
    order_id: 1,
    stored_total: "$order_total",
    calculated_total: { $round: [{ $sum: { $map: {
      input: "$items", as: "line",
      in: { $multiply: ["$$line.quantity", "$$line.unit_price"] }
    } } }, 2] }
  } },
  { $match: { $expr: { $gt: [{ $abs: { $subtract: ["$stored_total", "$calculated_total"] } }, 0.01] } } },
  { $count: "mismatched_totals" }
]).toArray());

print("\n=== BASIC QUERIES ===");
print("Q1 completed orders:", orders.countDocuments({ status: "Completed" }));
print("Q1b orders by status:");
printjson(orders.aggregate([
  { $group: { _id: "$status", orders: { $sum: 1 } } },
  { $sort: { orders: -1 } }
]).toArray());

print("Q2 recent completed orders:");
printjson(orders.find(
  { status: "Completed" },
  { _id: 0, order_id: 1, customer_id: 1, ordered_at: 1, order_total: 1 }
).sort({ ordered_at: -1 }).limit(5).toArray());

print("Q3 five highest completed orders:");
printjson(orders.find(
  { status: "Completed", order_total: { $exists: true } },
  { _id: 0, order_id: 1, channel: 1, order_total: 1 }
).sort({ order_total: -1 }).limit(5).toArray());

print("Q4 orders by channel:");
printjson(orders.aggregate([
  { $group: { _id: "$channel", orders: { $sum: 1 } } },
  { $sort: { orders: -1 } }
]).toArray());

print("Q5 relationship-aware order/customer query:");
printjson(orders.aggregate([
  { $sort: { ordered_at: -1 } },
  { $limit: 5 },
  { $lookup: { from: "customers", localField: "customer_id", foreignField: "customer_id", as: "customer" } },
  { $unwind: "$customer" },
  { $project: { _id: 0, order_id: 1, status: 1, segment: "$customer.segment", campus_zone: "$customer.campus_zone" } }
]).toArray());

print("Q6 product performance on completed orders:");
printjson(orders.aggregate([
  { $match: { status: "Completed" } },
  { $unwind: "$items" },
  { $group: {
    _id: "$items.product_id",
    units_sold: { $sum: "$items.quantity" },
    sales_inr: { $sum: { $multiply: ["$items.quantity", "$items.unit_price"] } }
  } },
  { $lookup: { from: "products", localField: "_id", foreignField: "product_id", as: "product" } },
  { $unwind: "$product" },
  { $project: {
    _id: 0, product_id: "$_id", title: "$product.title", category: "$product.category",
    units_sold: 1, sales_inr: { $round: ["$sales_inr", 2] }
  } },
  { $sort: { sales_inr: -1 } },
  { $limit: 10 }
]).toArray());

print("\n=== END ASSIGNMENT 1 ===");
