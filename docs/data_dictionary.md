# Data dictionary and relational model

| Source | Grain | Key | Relationships / notes |
|---|---|---|---|
| customers | One customer-order record | customer_id | customer_unique_id connects repeat behavior across records |
| geolocation | One postal-prefix coordinate record | No unique key | Repeated zip prefixes; aggregate before joining |
| sellers | One seller | seller_id | One seller to many order items |
| products | One product | product_id | One product to many order items |
| category translation | One Portuguese-English mapping | product_category_name | Some categories may be null/untranslated |
| orders | One order | order_id | Parent of items, payments and reviews |
| order_items | One order line | order_id + order_item_id | Many rows per order |
| order_payments | One payment record/installment | order_id + payment_sequential | Many rows per order |
| order_reviews | One source review row | review_id repeats | Surrogate key required to retain all rows |

## KPI definitions
- Item sales value = SUM(order_items.price); excludes freight and is not profit or full accounting revenue.
- Freight value = SUM(order_items.freight_value), reported separately.
- Payment value = SUM(order_payments.payment_value); distinct from item sales value.
- Repeat customer = customer_unique_id with at least two distinct orders.
- Late delivery = delivered timestamp later than estimated timestamp among delivered orders with both timestamps.
- Review average = mean review_score over supplied review rows.

## Join safety
Orders to items, payments, and reviews are one-to-many. Never join raw item rows to raw payment rows and sum either measure; aggregate each child to order_id first. Geolocation also has repeated postal prefixes and needs a documented aggregation strategy.
