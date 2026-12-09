-- Analytical views. Base tables are created with typed columns and constraints by src/database.py.
CREATE VIEW order_item_totals AS
SELECT order_id, COUNT(*) AS units, SUM(price_cents) AS revenue_cents,
       SUM(freight_cents) AS freight_cents
FROM items GROUP BY order_id;

CREATE VIEW sales_orders AS
SELECT o.order_id, c.customer_unique_id, c.customer_city, c.customer_state,
       DATE(o.order_purchase_timestamp) AS purchase_date,
       STRFTIME('%Y-%m', o.order_purchase_timestamp) AS month,
       STRFTIME('%Y', o.order_purchase_timestamp) AS year,
       t.units, t.revenue_cents, t.freight_cents
FROM orders o JOIN customers c USING(customer_id)
JOIN order_item_totals t USING(order_id)
WHERE o.order_status = 'delivered';

CREATE VIEW sales_items AS
SELECT i.*, COALESCE(t.product_category_name_english, p.product_category_name, 'Unknown') AS category
FROM items i JOIN sales_orders s USING(order_id)
JOIN products p USING(product_id)
LEFT JOIN translation t USING(product_category_name);

CREATE VIEW sales_payments AS
SELECT p.* FROM payments p JOIN sales_orders s USING(order_id);

CREATE VIEW historical_customers AS
SELECT customer_unique_id, MIN(purchase_date) AS first_purchase,
       MAX(purchase_date) AS last_purchase, COUNT(*) AS frequency,
       SUM(revenue_cents) AS monetary_cents
FROM sales_orders GROUP BY customer_unique_id;
