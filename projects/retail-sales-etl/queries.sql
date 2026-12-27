-- Run against the SQLite database created by pipeline.py
SELECT category, COUNT(*) AS order_count, SUM(quantity) AS units,
       SUM(quantity * unit_price_cents) / 100.0 AS revenue_inr
FROM sales GROUP BY category ORDER BY revenue_inr DESC;
SELECT order_date, SUM(quantity * unit_price_cents) / 100.0 AS daily_revenue
FROM sales GROUP BY order_date ORDER BY order_date;
SELECT COUNT(*) AS orders, COUNT(DISTINCT order_id) AS unique_orders
FROM sales;
