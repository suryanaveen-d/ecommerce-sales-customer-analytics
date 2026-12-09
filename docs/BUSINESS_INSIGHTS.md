# Business findings

The observed extract contains 96,478 delivered orders, 110,197 item lines and 93,358 distinct buyers. Merchandise revenue was **BRL 13,221,498.11** and average order value was **BRL 137.04**. Freight and recorded payments totaled BRL 2,198,275.64 and BRL 15,422,461.77 respectively. [Validated metrics](../outputs/reports/metrics.json)

| Observation and evidence | Business interpretation and action | Limitation |
|---|---|---|
| São Paulo state contributed BRL 5.07 million (38.33%) and 40,501 orders. Rio de Janeiro state contributed 13.31% and Minas Gerais 11.74%. | Compare fulfillment performance in the top three states before allocating additional regional capacity. | Destination sales do not measure market penetration or profitability. |
| Health & beauty led revenue at BRL 1.23 million (9.33%). Bed, bath & table led units with 10,953 lines and generated BRL 1.02 million. | Track unit and revenue leaders separately for assortment decisions. | Costs and stock availability are unavailable. |
| The two lowest-revenue observed product IDs each recorded one line and BRL 2.20 and 2.29. | Review price, listing age, traffic and inventory before changing the assortment. | Listing exposure and age are unavailable. Zero-sale products are outside the ranking. |
| November 2017 reached BRL 987,765.37, up 52.37% from October. June 2018 declined 12.43% from May, and August declined 3.38% from July. | Investigate seller mix and promotional calendars behind the peak and declines. | Campaign exposure is unknown. Later months may reflect fulfillment lag. |
| 2,801 buyers (3.00%) placed multiple eligible orders. Their average historical spend was BRL 260.05 versus BRL 137.96 for one-time buyers. | Track second-order conversion by cohort and evaluate post-purchase outreach with a holdout before scaling. | Historical spend partly reflects having extra orders, and purchase histories are bounded. |
| The rules place 9,468 buyers in At Risk, representing BRL 4.01 million in historical spend. The New Customers segment is empty. | Scope a small win-back test and revisit snapshot timing for operational reporting. | Segment sizes reflect rules and the 50-day gap between the last eligible purchase and the snapshot. |
| Credit card represented BRL 12.10 million, or 78.46% of recorded eligible payment value. Of 74,586 credit-card records, 24,759 used one installment. | Prioritize card checkout reliability and preserve boleto support. | Tender rows can share orders. Attempts and payment costs are unavailable. |
| Among cohorts with an observable next month, 421 of 87,213 buyers (0.48%) placed an eligible order in that month. December 2016 had just one cohort member. | Compare mature cohorts with denominators visible and examine longer repeat windows. | Cohort activity can miss purchases outside the capture window. |

One eligible order has no recorded tender. Of the eligible orders with a tender, 569 differ from recorded item price plus freight. Keep these measures distinct and investigate adjustments from accounting records before treating them as reconciled finance totals. [Data quality audit](../outputs/reports/data_quality.json)
