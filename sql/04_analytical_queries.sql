USE olist_analytics;
-- Executive KPIs; items aggregated to order grain.
WITH item_order AS (SELECT order_id,SUM(price) item_sales_value,SUM(freight_value) freight_value FROM order_items GROUP BY order_id)
SELECT COUNT(DISTINCT o.order_id) total_orders,COUNT(DISTINCT CASE WHEN order_status='delivered' THEN o.order_id END) delivered_orders,ROUND(SUM(io.item_sales_value),2) item_sales_value,ROUND(SUM(io.freight_value),2) freight_value FROM orders o LEFT JOIN item_order io ON o.order_id=io.order_id;
-- Monthly item sales trend.
WITH item_order AS (SELECT order_id,SUM(price) item_sales_value FROM order_items GROUP BY order_id)
SELECT DATE_FORMAT(o.order_purchase_timestamp,'%Y-%m') purchase_month,COUNT(DISTINCT o.order_id) orders,ROUND(SUM(io.item_sales_value),2) item_sales_value FROM orders o LEFT JOIN item_order io ON o.order_id=io.order_id GROUP BY DATE_FORMAT(o.order_purchase_timestamp,'%Y-%m') ORDER BY purchase_month;
-- Category contribution.
SELECT COALESCE(t.product_category_name_english,p.product_category_name,'Unknown / not provided') category,COUNT(*) items_sold,ROUND(SUM(i.price),2) item_sales_value FROM order_items i JOIN products p ON i.product_id=p.product_id LEFT JOIN category_translation t ON p.product_category_name=t.product_category_name GROUP BY category ORDER BY item_sales_value DESC;
-- Repeat customers.
WITH cc AS (SELECT c.customer_unique_id,COUNT(DISTINCT o.order_id) order_count FROM customers c JOIN orders o ON c.customer_id=o.customer_id GROUP BY c.customer_unique_id)
SELECT COUNT(*) unique_customers,SUM(order_count>=2) repeat_customers,ROUND(100*SUM(order_count>=2)/COUNT(*),2) repeat_rate_pct FROM cc;
-- Payment mix, independently aggregated.
SELECT payment_type,COUNT(*) payment_records,ROUND(SUM(payment_value),2) payment_value FROM order_payments GROUP BY payment_type ORDER BY payment_value DESC;
-- Delivery performance.
SELECT COUNT(*) eligible_delivered_orders,SUM(order_delivered_customer_date>order_estimated_delivery_date) late_orders,ROUND(100*SUM(order_delivered_customer_date>order_estimated_delivery_date)/COUNT(*),2) late_rate_pct FROM orders WHERE order_status='delivered' AND order_delivered_customer_date IS NOT NULL AND order_estimated_delivery_date IS NOT NULL;
-- Review score vs delivery timeliness.
SELECT CASE WHEN o.order_delivered_customer_date>o.order_estimated_delivery_date THEN 'Late' ELSE 'On time' END delivery_timing,COUNT(*) review_rows,ROUND(AVG(r.review_score),2) avg_review_score FROM order_reviews r JOIN orders o ON r.order_id=o.order_id WHERE o.order_status='delivered' AND o.order_delivered_customer_date IS NOT NULL AND o.order_estimated_delivery_date IS NOT NULL GROUP BY delivery_timing;
-- Seller state performance.
SELECT s.seller_state,COUNT(*) items_sold,ROUND(SUM(i.price),2) item_sales_value FROM order_items i JOIN sellers s ON i.seller_id=s.seller_id GROUP BY s.seller_state ORDER BY item_sales_value DESC;
