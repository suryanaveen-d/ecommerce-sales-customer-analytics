-- name: purchase_frequency | Quantify the customer frequency distribution.
SELECT frequency, COUNT(*) AS customers FROM historical_customers GROUP BY frequency ORDER BY frequency;
-- name: repeat_customers | Count repeat buyers and estimate their share.
SELECT SUM(CASE WHEN frequency > 1 THEN 1 ELSE 0 END) AS repeat_customers,
       AVG(CASE WHEN frequency > 1 THEN 1.0 ELSE 0.0 END) AS repeat_rate
FROM historical_customers;
-- name: one_time_customers | Size the one-time buyer population.
SELECT COUNT(*) AS customers FROM historical_customers WHERE frequency = 1;
-- name: highest_spenders | Identify the biggest observed historical customer values.
SELECT customer_unique_id, monetary_cents, frequency FROM historical_customers
ORDER BY monetary_cents DESC, customer_unique_id LIMIT 20;
-- name: customer_spending | Estimate customer-level historical spend.
SELECT AVG(monetary_cents) AS average_spend_cents, COUNT(*) AS customers FROM historical_customers;
-- name: monthly_activity | Separate newly observed buyers from returning buyers each month.
SELECT s.month, COUNT(DISTINCT s.customer_unique_id) AS active_buyers,
       COUNT(DISTINCT CASE WHEN s.month = SUBSTR(h.first_purchase,1,7) THEN s.customer_unique_id END) AS new_buyers,
       COUNT(DISTINCT CASE WHEN s.month > SUBSTR(h.first_purchase,1,7) THEN s.customer_unique_id END) AS returning_buyers
FROM sales_orders s JOIN historical_customers h USING(customer_unique_id) GROUP BY s.month ORDER BY s.month;
-- name: customer_ranking | Rank buyers by their historical item spend with shared ranks for ties.
SELECT customer_unique_id, monetary_cents,
       DENSE_RANK() OVER (ORDER BY monetary_cents DESC) AS spending_rank
FROM historical_customers ORDER BY spending_rank, customer_unique_id;
-- name: purchase_intervals | Estimate observed elapsed days between successive eligible orders.
WITH sequenced AS (
  SELECT customer_unique_id, order_id, purchase_date,
         LAG(purchase_date) OVER (PARTITION BY customer_unique_id ORDER BY purchase_date, order_id) AS previous
  FROM sales_orders
)
SELECT customer_unique_id, order_id, purchase_date, previous,
       CAST(JULIANDAY(purchase_date) - JULIANDAY(previous) AS INTEGER) AS days_between
FROM sequenced WHERE previous IS NOT NULL ORDER BY customer_unique_id, purchase_date, order_id;
-- name: segmentation | Assign customer segments at the first day after the order dataset ends.
WITH rfm AS (
 SELECT *, CAST(JULIANDAY((SELECT DATE(MAX(order_purchase_timestamp), '+1 day') FROM orders))
                   - JULIANDAY(last_purchase) AS INTEGER) AS recency
 FROM historical_customers
)
SELECT customer_unique_id, recency, frequency, monetary_cents,
 CASE
   WHEN recency <= 90 AND frequency >= 3 AND monetary_cents > 20000 THEN 'Champions'
   WHEN recency <= 180 AND frequency >= 2 THEN 'Loyal Customers'
   WHEN recency <= 30 AND frequency = 1 THEN 'New Customers'
   WHEN recency <= 90 THEN 'Potential Loyalists'
   WHEN recency <= 365 AND (frequency >= 2 OR monetary_cents > 20000) THEN 'At Risk'
   WHEN recency <= 365 THEN 'Hibernating'
   ELSE 'Lost Customers'
 END AS segment
FROM rfm ORDER BY customer_unique_id;
