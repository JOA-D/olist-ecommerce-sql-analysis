USE olist_analytics;
-- Row counts
SELECT 'customers' table_name,COUNT(*) row_count FROM customers UNION ALL SELECT 'orders',COUNT(*) FROM orders UNION ALL SELECT 'items',COUNT(*) FROM order_items UNION ALL SELECT 'payments',COUNT(*) FROM order_payments UNION ALL SELECT 'reviews',COUNT(*) FROM order_reviews UNION ALL SELECT 'products',COUNT(*) FROM products UNION ALL SELECT 'sellers',COUNT(*) FROM sellers UNION ALL SELECT 'geolocation',COUNT(*) FROM geolocation UNION ALL SELECT 'category_translation',COUNT(*) FROM category_translation;
-- Key uniqueness
SELECT COUNT(*)-COUNT(DISTINCT customer_id) duplicate_customer_ids FROM customers;
SELECT COUNT(*)-COUNT(DISTINCT order_id) duplicate_order_ids FROM orders;
SELECT COUNT(*)-COUNT(DISTINCT CONCAT(order_id,'#',order_item_id)) duplicate_item_keys FROM order_items;
SELECT COUNT(*)-COUNT(DISTINCT CONCAT(order_id,'#',payment_sequential)) duplicate_payment_keys FROM order_payments;
SELECT COUNT(*)-COUNT(DISTINCT review_id) repeated_review_ids FROM order_reviews;
-- Foreign-key orphan checks (expected zero)
SELECT COUNT(*) orphan_order_customers FROM orders o LEFT JOIN customers c ON o.customer_id=c.customer_id WHERE c.customer_id IS NULL;
SELECT COUNT(*) orphan_item_orders FROM order_items i LEFT JOIN orders o ON i.order_id=o.order_id WHERE o.order_id IS NULL;
SELECT COUNT(*) orphan_item_products FROM order_items i LEFT JOIN products p ON i.product_id=p.product_id WHERE i.product_id IS NOT NULL AND p.product_id IS NULL;
SELECT COUNT(*) orphan_item_sellers FROM order_items i LEFT JOIN sellers s ON i.seller_id=s.seller_id WHERE i.seller_id IS NOT NULL AND s.seller_id IS NULL;
SELECT COUNT(*) orphan_payment_orders FROM order_payments p LEFT JOIN orders o ON p.order_id=o.order_id WHERE o.order_id IS NULL;
SELECT COUNT(*) orphan_review_orders FROM order_reviews r LEFT JOIN orders o ON r.order_id=o.order_id WHERE r.order_id IS NOT NULL AND o.order_id IS NULL;
-- Value checks
SELECT COUNT(*) negative_prices FROM order_items WHERE price<0;
SELECT COUNT(*) invalid_review_scores FROM order_reviews WHERE review_score NOT BETWEEN 1 AND 5;
