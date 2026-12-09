# Power BI export dictionary

All CSVs use UTF-8, a header row, and a comma delimiter. Monetary integers are BRL cents. IDs are anonymized and must be imported as Text.

| CSV | Grain | Text | Date | Whole number or Boolean |
|---|---|---|---|---|
| Date | One calendar day, across full years containing eligible orders | month (YYYY-MM) | purchase_date | year; complete_month (Boolean) |
| Orders | One eligible delivered order | order_id, customer_unique_id, customer_city, customer_state | purchase_date | units, revenue_cents, freight_cents |
| Items | One product line per order sequence | order_id, product_id, seller_id | | order_item_id, price_cents, freight_cents |
| Products | One product appearing in eligible Items | product_id, category | | |
| Payments | One tender record per payment sequence | order_id, payment_type | | payment_sequential, payment_installments, payment_cents |
| Customers | One buyer, full-history snapshot | customer_unique_id, segment | first_purchase, last_purchase | frequency, monetary_cents, recency, r_score, f_score, m_score |

Customer state and city describe the order's delivery destination. The same buyer can appear in multiple destinations. Date filtering uses purchase rather than delivery dates. Products contain an English label when available, source-language fallback otherwise, and Unknown for missing categories.
