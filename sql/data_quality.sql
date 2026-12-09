PRAGMA integrity_check;
PRAGMA foreign_key_check;
-- Delivered statuses without a recorded product line are excluded from merchandise metrics.
SELECT COUNT(*) AS delivered_without_items
FROM orders o LEFT JOIN order_item_totals t USING(order_id)
WHERE o.order_status='delivered' AND t.order_id IS NULL;
-- Payment and item amounts can differ. Compare only at the order grain.
WITH tender AS (SELECT order_id, SUM(payment_cents) AS paid FROM sales_payments GROUP BY order_id)
SELECT COUNT(*) AS sales_orders, SUM(CASE WHEN paid IS NULL THEN 1 ELSE 0 END) AS missing_payment,
       SUM(CASE WHEN paid <> revenue_cents + freight_cents THEN 1 ELSE 0 END) AS value_mismatches
FROM sales_orders LEFT JOIN tender USING(order_id);
