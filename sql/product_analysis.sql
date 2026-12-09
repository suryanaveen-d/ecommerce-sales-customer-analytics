-- name: top_products | Identify leading product IDs by units with deterministic ties.
SELECT product_id, COUNT(*) AS units, SUM(price_cents) AS revenue_cents
FROM sales_items GROUP BY product_id ORDER BY units DESC, product_id LIMIT 20;
-- name: lowest_products | Inspect observed products with the least merchandise revenue.
SELECT product_id, COUNT(*) AS units, SUM(price_cents) AS revenue_cents
FROM sales_items GROUP BY product_id ORDER BY revenue_cents, product_id LIMIT 20;
-- name: categories | Compare category unit volume and merchandise revenue.
SELECT category, COUNT(*) AS units, SUM(price_cents) AS revenue_cents
FROM sales_items GROUP BY category ORDER BY revenue_cents DESC;
-- name: product_rank | Report dense product revenue ranks within category.
WITH products_by_category AS (
  SELECT category, product_id, SUM(price_cents) AS revenue_cents
  FROM sales_items GROUP BY category, product_id
)
SELECT *, DENSE_RANK() OVER (PARTITION BY category ORDER BY revenue_cents DESC) AS category_rank
FROM products_by_category ORDER BY category, category_rank, product_id;
-- name: category_contribution | Measure each category's share of delivered merchandise sales.
SELECT category, SUM(price_cents) AS revenue_cents,
       1.0 * SUM(price_cents) / (SELECT SUM(price_cents) FROM sales_items) AS share
FROM sales_items GROUP BY category ORDER BY share DESC;
