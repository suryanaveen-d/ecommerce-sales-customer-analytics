# Dataset provenance and structure

Olist published the **Brazilian E-Commerce Public Dataset by Olist**, an anonymized extract of real Brazilian marketplace transactions from 2016–2018. The official Kaggle listing and API returned HTTP 403 in the Cloud session. The run acquired the nine original-format CSVs from a pinned teaching mirror on 9 December 2026 IST. The mirror describes its modification as gzip compression only. Comparison with an official Kaggle archive was blocked by access. The run's hashes and retrieval timestamp are recorded in [source_manifest.json](source_manifest.json). [Original publisher listing](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) · [Pinned teaching mirror](https://github.com/labzinho/dataset-olist/tree/6e7f3d9b614655007f94dda9063ac3d5fb14fed9)

The mirror identifies the dataset license as CC BY-NC-SA 4.0. Attribute Olist and the original listing, disclose changes, use the data under the noncommercial condition and apply the same license when sharing adaptations. The repository's MIT license applies to project code. Derived published analysis artifacts are attributed to Olist and provided under CC BY-NC-SA 4.0 to the extent they are adaptations. [CC BY-NC-SA 4.0 terms](https://creativecommons.org/licenses/by-nc-sa/4.0/)

At final audit, a fresh download from the pinned revision matched all nine recorded SHA-256 values. The mirror publishes the full CC BY-NC-SA 4.0 text and attributes the CSVs to Olist. Kaggle remained inaccessible from Cloud, so publisher-file equivalence rests on the mirror's statement. The repository carries source code and aggregate reporting outputs. Raw and cleaned CSVs, SQLite, customer-level exports and PBIX files remain local. [Pinned source license](https://github.com/labzinho/dataset-olist/blob/6e7f3d9b614655007f94dda9063ac3d5fb14fed9/LICENSE)

| Logical table | Raw rows | Grain/key |
|---|---:|---|
| customers | 99,441 | Order-specific customer ID |
| orders | 99,441 | Order ID |
| items | 112,650 | Order ID + item sequence |
| payments | 103,886 | Order ID + payment sequence |
| products | 32,951 | Product ID |
| sellers | 3,095 | Seller ID |
| reviews | 99,224 | Review records; review ID can repeat |
| geolocation | 1,000,163 | Coordinate observations; ZIP prefixes repeat |
| translation | 71 | Portuguese product category |

Order customer ID joins customers. Customer unique ID identifies buyers across orders. Item lines join products and sellers. Reviews and tenders join via order ID. The ZIP prefix geo relationship is many-to-many. Revenue by city/state uses customer delivery fields directly. Reviews and geolocation are inspected and loaded, with geography coordinates outside the analysis scope. [Column dictionary](DATA_DICTIONARY.md)
