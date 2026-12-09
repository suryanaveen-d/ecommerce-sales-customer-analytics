-- name: total_sales | Quantify delivered merchandise sales in BRL cents.
SELECT SUM(revenue_cents) AS revenue_cents FROM sales_orders;
-- name: total_orders | Count delivered orders with item lines.
SELECT COUNT(*) AS orders FROM sales_orders;
-- name: average_order_value | Estimate merchandise value per eligible order in cents.
SELECT AVG(revenue_cents) AS average_order_cents FROM sales_orders;
-- name: monthly_sales | Trend revenue and transaction volume by purchase month.
SELECT month, SUM(revenue_cents) AS revenue_cents, COUNT(*) AS orders FROM sales_orders GROUP BY month ORDER BY month;
-- name: yearly_sales | Compare observed calendar-year totals.
SELECT year, SUM(revenue_cents) AS revenue_cents, COUNT(*) AS orders FROM sales_orders GROUP BY year ORDER BY year;
-- name: daily_sales | Identify high-volume purchase dates.
SELECT purchase_date, SUM(revenue_cents) AS revenue_cents, COUNT(*) AS orders FROM sales_orders GROUP BY purchase_date ORDER BY purchase_date;
-- name: states | Compare state revenue, orders and distinct buyers.
SELECT customer_state, SUM(revenue_cents) AS revenue_cents, COUNT(*) AS orders,
       COUNT(DISTINCT customer_unique_id) AS customers
FROM sales_orders GROUP BY customer_state ORDER BY revenue_cents DESC;
-- name: cities | Compare shipping cities within states.
SELECT customer_state, customer_city, SUM(revenue_cents) AS revenue_cents,
       COUNT(*) AS orders, COUNT(DISTINCT customer_unique_id) AS customers
FROM sales_orders GROUP BY customer_state, customer_city ORDER BY revenue_cents DESC;
-- name: order_status | Track order outcomes for every recorded order.
SELECT order_status, COUNT(*) AS orders FROM orders GROUP BY order_status ORDER BY orders DESC;
-- name: payment_methods | Separate recorded value, payment rows and order reach.
SELECT payment_type, SUM(payment_cents) AS payment_cents, COUNT(*) AS records,
       COUNT(DISTINCT order_id) AS orders
FROM sales_payments GROUP BY payment_type ORDER BY payment_cents DESC;
-- name: installments | Identify installment usage by instrument.
SELECT payment_type, payment_installments, COUNT(*) AS records, SUM(payment_cents) AS payment_cents
FROM sales_payments GROUP BY payment_type, payment_installments ORDER BY payment_type, payment_installments;
-- name: running_revenue | Track accumulated observed sales by purchase month.
WITH monthly AS (SELECT month, SUM(revenue_cents) AS revenue_cents FROM sales_orders GROUP BY month)
SELECT month, revenue_cents, SUM(revenue_cents) OVER (ORDER BY month ROWS UNBOUNDED PRECEDING) AS cumulative_cents
FROM monthly ORDER BY month;
-- name: month_over_month | Compare adjacent complete months with positive prior sales.
WITH RECURSIVE bounds AS (
  SELECT DATE(MIN(order_purchase_timestamp), 'start of month') AS first,
         MIN(DATE(MAX(order_purchase_timestamp), 'start of month'),
             (SELECT DATE(MAX(purchase_date), 'start of month', '+1 month') FROM sales_orders)) AS last
  FROM orders
), months(day) AS (
  SELECT DATE(first, '+1 month') FROM bounds WHERE DATE(first, '+1 month') < last UNION ALL
  SELECT DATE(day, '+1 month') FROM months, bounds WHERE DATE(day, '+1 month') < last
), monthly AS (
  SELECT month, SUM(revenue_cents) AS revenue FROM sales_orders GROUP BY month
), lagged AS (
  SELECT SUBSTR(day,1,7) AS month, COALESCE(revenue,0) AS revenue,
         LAG(COALESCE(revenue,0)) OVER (ORDER BY day) AS prior
  FROM months LEFT JOIN monthly ON monthly.month = SUBSTR(day,1,7)
)
SELECT month, revenue AS revenue_cents, prior AS prior_cents,
       CASE WHEN prior > 0 THEN 1.0 * revenue / prior - 1 END AS growth
FROM lagged ORDER BY month;
