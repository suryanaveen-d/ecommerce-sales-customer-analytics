# Power BI Desktop implementation

Generate the six validated CSV files with `python -m scripts.run_pipeline`. Microsoft Power BI Desktop is required for authoring the interactive report. This project ran in Debian Linux. The PBIX, Desktop-side DAX evaluation, visual interactions and dashboard screenshots remain pending.

## Import and model

1. On Windows, open Power BI Desktop and use **Get data → Text/CSV** for each file in `outputs/exports/`. Name queries `Date`, `Orders`, `Items`, `Payments`, `Products`, and `Customers`.
2. In Power Query, use UTF-8 and comma delimiters. Apply types from [the export dictionary](data_dictionary.md). For dates use the ISO yyyy-MM-dd values. Keep all IDs as Text. Close & Apply.
3. In Model view, remove inferred relationships that differ from the table below. Set each listed relationship to active, one-to-many, single-direction from the left-hand table. Under **File → Options → Data Load**, disable auto date/time for the current file. Mark Date as a date table using `purchase_date`.
4. Add the [DAX measures](dax_measures.md). Hide join keys and unformatted cent fields in Report view where users do not need them.

| One side | Many side |
|---|---|
| Date.purchase_date | Orders.purchase_date |
| Customers.customer_unique_id | Orders.customer_unique_id |
| Orders.order_id | Items.order_id |
| Orders.order_id | Payments.order_id |
| Products.product_id | Items.product_id |

## Report pages

Use 16:9 pages, a page navigator across the top, and a consistent report grid. Use navy #18283C for text, blue #176786 for revenue and amber #D48123 for secondary emphasis. Include purchased-date and state slicers synced across pages. Add a category slicer for merchandise visuals and a state-dependent city slicer on the regional page. Use Edit interactions for the payment visuals.

| Page | Visuals and field assignments |
|---|---|
| Executive overview | Cards for Revenue, Orders Count, Average Order Value, Active Customers and Repeat Purchase Rate. Line by Date.month for Revenue. |
| Sales performance | Separate lines for Revenue and Orders Count by month. Full-Month Revenue Growth column chart with no-data dates disabled. Category bar by Revenue, plus a product detail table with Units and Revenue. |
| Customer analytics | Cards for Active, One-Time and Repeat Customers. Use Date.month for a stacked column chart of Newly Observed Buyers and Returning Buyers. Use Active Customers for segment and snapshot-frequency bars. Historical Spend per Active Buyer by segment. |
| Regional performance | State and city ranked bars for Revenue. State-by-city matrix with Orders Count, Revenue and Active Customers. Use state plus city together to distinguish same-named cities. |
| Product and payment | Top-10 product bar by Units, category bar with Category Revenue Share, payment method bar by Reported Payment Value and installment table with Payment Records and Payment Order Reach. |

## Desktop acceptance checks

1. With filters cleared, compare cards and payment totals against [metrics.json](../outputs/reports/metrics.json). AOV should agree to two decimal places.
2. Check August 2018 against the SQL growth output and confirm growth is blank for partial month selections. September 2018 is outside the growth window because it follows the last month with delivered activity.
3. Select São Paulo state and compare to the generated state query. Select a category and compare its revenue to the category result. Payment visuals should stay scoped to date and geography.
4. Confirm the historical RFM segment labels are unchanged across date selections while Active Customers within each segment responds to filters.
5. With date, product and region filters cleared, compare the monthly new and returning counts against `outputs/sql/monthly_activity.csv`. One-Time Customers uses observed order frequency in the visible selection. Newly Observed Buyers uses first eligible purchase month.
6. Save as `dashboard/powerbi_dashboard.pbix`. Capture authentic Power BI screenshots after these checks. Keep the PBIX local if it embeds Olist data.
