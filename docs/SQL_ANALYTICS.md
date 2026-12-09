# SQL query catalog

Run the pipeline to execute the catalog and write local CSV results to `outputs/sql/`. To run one query interactively, open `data/processed/olist.sqlite` and execute the statement following the matching `-- name:` marker. Queries use SQLite CTEs, joins, scalar subqueries, aggregates, CASE and window functions. All monetary columns ending in `_cents` are BRL cents.

| Query | Business purpose |
|---|---|
| `purchase_frequency` | Quantify the customer frequency distribution. |
| `repeat_customers` | Count repeat buyers and estimate their share. |
| `one_time_customers` | Size the one-time buyer population. |
| `highest_spenders` | Identify the biggest observed historical customer values. |
| `customer_spending` | Estimate customer-level historical spend. |
| `monthly_activity` | Separate newly observed buyers from returning buyers each month. |
| `customer_ranking` | Rank buyers by their historical item spend with shared ranks for ties. |
| `purchase_intervals` | Estimate observed elapsed days between successive eligible orders. |
| `segmentation` | Assign customer segments at the first day after the order dataset ends. |
| `top_products` | Identify leading product IDs by units with deterministic ties. |
| `lowest_products` | Inspect observed products with the least merchandise revenue. |
| `categories` | Compare category unit volume and merchandise revenue. |
| `product_rank` | Report dense product revenue ranks within category. |
| `category_contribution` | Measure each category's share of delivered merchandise sales. |
| `total_sales` | Quantify delivered merchandise sales in BRL cents. |
| `total_orders` | Count delivered orders with item lines. |
| `average_order_value` | Estimate merchandise value per eligible order in cents. |
| `monthly_sales` | Trend revenue and transaction volume by purchase month. |
| `yearly_sales` | Compare observed calendar-year totals. |
| `daily_sales` | Identify high-volume purchase dates. |
| `states` | Compare state revenue, orders and distinct buyers. |
| `cities` | Compare shipping cities within states. |
| `order_status` | Track order outcomes for every recorded order. |
| `payment_methods` | Separate recorded value, payment rows and order reach. |
| `installments` | Identify installment usage by instrument. |
| `running_revenue` | Track accumulated observed sales by purchase month. |
| `month_over_month` | Compare adjacent complete months with positive prior sales. |
