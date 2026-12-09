# Methodology and analytical choices

## Cleaning and validity

Read all nine files as strings, retain the source IDs and check exact schema and manifest SHA-256. Trim and standardize location and status text. Preserve ZIP prefixes as five-character text. Parse dates strictly as source-local timestamps with no assumed timezone. Keep nullable optional timestamps, review text and product attributes. Preserve untranslated Portuguese labels and use Unknown when category is missing. Duplicate normalized rows are removed and counted. Conflicting keys, missing essential identifiers, malformed dates, negative or sub-cent money, and foreign key violations stop execution. Geolocation has no declared unique ZIP key. Some coordinates fall outside a broad Brazil bounding box and are counted in the QA report. They stay in the cleaned table and do not feed sales geography.

Inspect cents and order-size quantiles. High prices remain because range alone cannot distinguish legitimate high-value merchandise from a source error. A zero installment or payment amount remains as a source observation. Compare payment totals to item price plus freight by order and report discrepancies without imputing values. [Data quality report](../outputs/reports/data_quality.json)

## KPI definitions

| Metric | Definition |
|---|---|
| Total merchandise revenue | Sum item price, in exact BRL cents, for orders marked delivered with at least one item |
| Total orders | Eligible distinct order IDs; status distribution uses every raw order |
| Average order value | Eligible item revenue divided by eligible orders |
| Freight | Sum recorded item freight separately |
| Payment value | Sum tender records for eligible orders, with each payment sequence counted once |
| Customers | Distinct stable buyer IDs over eligible orders |
| Repeat rate | Buyers with at least two distinct eligible orders divided by all observed eligible buyers |
| First-time activity | Buyer active in their first observed eligible purchase month |
| Returning activity | Buyer active in a month after their first observed eligible purchase month |
| Historical customer value | Cumulative observed merchandise spend per buyer |
| Regional contribution | Merchandise revenue within the order delivery geography divided by all merchandise revenue |

Revenue is observed merchandise value before costs, returns and refunds. Payment instrument reach can overlap. Purchasing timestamps determine day, month and year. For growth and cohorts, exclude the first raw calendar month and cap the end at the earlier of the final raw calendar month's start and the month after the last delivered purchase. Interior months without eligible orders are zero. Growth requires adjacent eligible calendar months and positive prior sales. An included calendar month can still have fulfillment lag or incomplete source coverage. Yearly totals are observed and include partial years. Low-base growth is sensitive to a handful of orders.

## RFM rules

Recency is calendar days between the buyer's most recent eligible purchase and 18 October 2018 for this run. That snapshot is one day after the dataset's maximum raw purchase date. Frequency counts distinct eligible orders. Monetary is total eligible item-price spend.

| Score | Recency in days | Frequency | Monetary in BRL |
|---:|---|---|---|
| 5 | 0–30 | ≥5 | >500 |
| 4 | 31–90 | 4 | >200–500 |
| 3 | 91–180 | 3 | >100–200 |
| 2 | 181–365 | 2 | >50–100 |
| 1 | >365 | 1 | ≤50 |

Apply segment rules in priority order. The first match wins. Score bands and segment thresholds are analyst choices informed by the sparse repeat history; they can be recalibrated for a different purchase cycle. The snapshot lag can leave some recent segments very small or empty.

1. **Champions** have recency ≤90, frequency ≥3 and monetary >BRL 200.
2. **Loyal Customers** have recency ≤180 and frequency ≥2.
3. **New Customers** have recency ≤30 and frequency equal to one.
4. **Potential Loyalists** have recency ≤90.
5. **At Risk** have recency ≤365 and either frequency ≥2 or monetary >BRL 200.
6. **Hibernating** have recency ≤365.
7. **Lost Customers** comprise all remaining buyers.

For cohorts, use first eligible month after the excluded boundary and distinct buyers per subsequent month. Keep boundary-cohort customers out of subsequent enrollment. Divide by cohort size at age zero. Visible months without activity are zeros, and unobservable future cells are blank. Retention here captures activity in each month and does not require consecutive activity. Purchase histories are subject to left and right censoring and can include same-day repeats.

The heatmap displays months 1–12 on a color scale capped at 1%. Labels show observed percentages, including values above the color cap. The cohort exports retain month zero and all available ages.
