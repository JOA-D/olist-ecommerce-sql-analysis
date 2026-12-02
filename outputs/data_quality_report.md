# Data quality assessment

## Table inventory
| Source CSV | Rows | Columns |
|---|---:|---:|
| customers | 99,441 | 5 |
| geolocation | 1,000,163 | 5 |
| order_items | 112,650 | 7 |
| order_payments | 103,886 | 5 |
| order_reviews | 99,224 | 7 |
| orders | 99,441 | 8 |
| products | 32,951 | 9 |
| sellers | 3,095 | 4 |
| category translation | 71 | 2 |

## Findings
- No duplicate key rows for customers, orders, products, sellers, order-item composite key, payment composite key, or category translation key.
- The source review_id repeats for **814 rows**; it is not a safe primary key. The MySQL schema uses a generated review_row_id and preserves every source row.
- All six tested relationships (orders-customers, items-orders, items-products, items-sellers, payments-orders, reviews-orders) have **zero orphan rows**.
- Geolocation has repeated postal prefixes. Aggregate before joining.
- Null delivery timestamps are not automatically errors; undelivered/cancelled orders may legitimately lack them.

See the CSV profiles in this folder for complete column-level null, key, and relationship checks.
