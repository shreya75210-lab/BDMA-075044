// Assignment 2 — Synthetic Indian e-commerce sales lines.
// Run after importing sales_lines.jsonl into bdma_a2.sales_lines.
const lines=db.getCollection("sales_lines");
lines.createIndex({line_id:1},{unique:true});
lines.createIndex({customer_id:1,invoice_date:1});
lines.createIndex({product_id:1,invoice_month:1});

print("\n=== CLEANED SALES COLLECTION RECONCILIATION ===");
printjson({
  sales_line_rows:lines.countDocuments({}),
  customer_id_present:lines.countDocuments({customer_id:{$exists:true}}),
  customer_id_missing:lines.countDocuments({customer_id:{$exists:false}}),
  sales_value_inr:lines.aggregate([
    {$group:{_id:null,total:{$sum:"$line_revenue_inr"}}},
    {$project:{_id:0,total:{$round:["$total",2]}}}
  ]).toArray()
});

// BP1 — CRM manager: customer repeat purchase and revenue contribution.
// $addToSet counts distinct invoices, not individual invoice-line rows.
print("\n=== BP1: TOP CUSTOMERS BY SALES VALUE ===");
printjson(lines.aggregate([
  {$match:{customer_id:{$exists:true},line_revenue_inr:{$gte:0}}},
  {$group:{_id:"$customer_id",invoices:{$addToSet:"$invoice_no"},revenue:{$sum:"$line_revenue_inr"},units:{$sum:"$quantity"}}},
  {$project:{_id:0,customer_id:"$_id",distinct_invoices:{$size:"$invoices"},revenue_inr:{$round:["$revenue",2]},units:1}},
  {$sort:{revenue_inr:-1,distinct_invoices:-1}},
  {$limit:10}
]).toArray());

print("\n=== BP1: ONE-TIME VS REPEAT CUSTOMERS ===");
printjson(lines.aggregate([
  {$match:{customer_id:{$exists:true}}},
  {$group:{_id:"$customer_id",invoices:{$addToSet:"$invoice_no"},revenue:{$sum:"$line_revenue_inr"}}},
  {$project:{invoice_count:{$size:"$invoices"},revenue:1}},
  {$group:{_id:{$cond:[{$gte:["$invoice_count",2]},"Repeat (2+ invoices)","One-time (1 invoice)"]},customers:{$sum:1},revenue:{$sum:"$revenue"}}},
  {$project:{_id:0,segment:"$_id",customers:1,revenue_inr:{$round:["$revenue",2]}}},
  {$sort:{revenue_inr:-1}}
]).toArray());

// BP2 — Merchandising manager: product, category and month sales contribution.
print("\n=== BP2: TOP PRODUCTS ===");
printjson(lines.aggregate([
  {$group:{_id:"$product_id",product_name:{$first:"$product_name"},category:{$first:"$category"},invoices:{$addToSet:"$invoice_no"},units:{$sum:"$quantity"},revenue:{$sum:"$line_revenue_inr"}}},
  {$project:{_id:0,product_id:"$_id",product_name:1,category:1,distinct_invoices:{$size:"$invoices"},units_sold:"$units",revenue_inr:{$round:["$revenue",2]}}},
  {$sort:{revenue_inr:-1}},
  {$limit:15}
]).toArray());

print("\n=== BP2: CATEGORY PERFORMANCE ===");
printjson(lines.aggregate([
  {$group:{_id:"$category",invoices:{$addToSet:"$invoice_no"},units:{$sum:"$quantity"},revenue:{$sum:"$line_revenue_inr"}}},
  {$project:{_id:0,category:"$_id",distinct_invoices:{$size:"$invoices"},units_sold:"$units",revenue_inr:{$round:["$revenue",2]}}},
  {$sort:{revenue_inr:-1}}
]).toArray());

print("\n=== BP2: MONTHLY PERFORMANCE ===");
printjson(lines.aggregate([
  {$group:{_id:"$invoice_month",invoices:{$addToSet:"$invoice_no"},units:{$sum:"$quantity"},revenue:{$sum:"$line_revenue_inr"}}},
  {$project:{_id:0,month:"$_id",distinct_invoices:{$size:"$invoices"},units_sold:"$units",revenue_inr:{$round:["$revenue",2]}}},
  {$sort:{month:1}}
]).toArray());

print("\n=== END ASSIGNMENT 2 ===");
