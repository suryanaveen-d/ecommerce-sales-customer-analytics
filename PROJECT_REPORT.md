# E-Commerce Sales & Customer Behaviour Analytics Platform

## Abstract

This project measures Brazilian marketplace sales, product and regional concentration and observed customer behavior using genuine Olist data. The analysis identified BRL 13.22 million in delivered merchandise across 96,478 sales orders. It delivers reproducible Python and SQL metrics, customer segments, retention cohorts and a Power BI reporting model.

## Introduction and problem statement

Order lines, payment sequences and order-specific customer accounts have different grains. Joining all three directly can inflate financial totals and misidentify repeat customers. The pipeline builds audited facts and documents common definitions for sales and business teams.

## Objectives

Measure marketplace sales, characterize buyer behavior, identify which categories and destinations drive sales, and build reporting inputs that reconcile to source data.

## Dataset and preprocessing

Olist published nine anonymized CSV tables covering commercial activity, customer delivery geography, reviews and product metadata. This run used a pinned teaching mirror after Cloud Kaggle access returned HTTP 403. It recorded hashes, validated schemas, retained optional nulls, removed 261,831 duplicate geolocation observations and converted money to exact integer cents. The largest item price was BRL 6,735 versus BRL 890 at the 99th percentile. High-value records were retained and profiled. [Dataset documentation](docs/DATASET_DOCUMENTATION.md) · [Quality audit](outputs/reports/data_quality.json)

## Exploratory and SQL analysis

The pipeline measures revenue and orders by day, month and year, product rankings, regional concentration and tender mix. Twenty-seven SQL queries use grouped aggregations, CTEs, dense ranks, running totals, month comparisons and purchase intervals. Pre-aggregated order totals and separate tender facts preserve financial grain. [SQL query catalog](docs/SQL_ANALYTICS.md)

## Customer analytics

Stable IDs identify unique buyers across orders. Repeat purchase rate was 3.00%, and historical value reflects cumulative observed merchandise spend. RFM uses explicit priority rules and fixed snapshot thresholds. The cohort matrix tracks each first-purchase month's subsequent activity and masks unavailable months. [Detailed methodology](docs/METHODOLOGY.md)

## Dashboard design

The Desktop specification covers executive metrics, sales, buyers, geography, and product and payment analysis. Single-direction relationships and grain-specific DAX support date, destination and category filtering. The validated CSV handoff is complete. Interactive report authoring and Desktop verification remain pending. [Dashboard guide](dashboard/README.md)

## Findings and recommendations

São Paulo state accounted for 38.33% of sales. Health & beauty led category revenue, and November 2017 saw a 52.37% increase from October. Compare regional delivery service levels before adjusting capacity, use both revenue and volume in assortment reviews, and examine promotion and seller mix before attributing monthly changes. Compare mature cohorts before defining retention targets. [Detailed business findings](docs/BUSINESS_INSIGHTS.md)

## Limitations and conclusion

The dataset lacks margins, marketing exposure, refund accounting and purchases outside the extract. Delivered sales near the end can be affected by fulfillment lag. RFM thresholds represent explicit analytical choices. Agreement between Python and SQL establishes reproducible results under the stated scope.
