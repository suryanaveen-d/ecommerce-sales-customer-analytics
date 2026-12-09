# Validation and observed execution

Executed on 9 December 2026 IST in Debian 13 with Python 3.12.14 and SQLite 3.53.1. Dependencies were installed in a workspace virtual environment. The run used genuine Olist records acquired from the pinned teaching mirror.

| Command | Observed outcome |
|---|---|
| `python -m scripts.download_data` | All nine CSVs downloaded and hashes recorded. |
| `python -m scripts.run_pipeline` | Nine cleaned tables, SQLite, 27 SQL outputs, RFM, cohorts, six validated BI exports and ten readable PNGs. |
| `python -m pytest -q` | 12 passed in 21.51 seconds. An unrelated AnyIO plugin from the Cloud system environment emitted one Pytest deprecation warning. |
| `python -m scripts.execute_notebooks` | All four notebooks executed with saved output. |
| `python -m scripts.run_pipeline --processed /workspace/work/repro/processed --output /workspace/work/repro/outputs` | Independent full run with the same raw manifest. Ten processed files and 59 pipeline outputs matched by SHA-256. |

The Pytest suite covers manifest/schema loading, leading-zero preservation, nullable timestamps, duplicate and missing-key behavior, exact and invalid monetary values, RFM thresholds, cohort observation boundaries, SQL integrity and query execution, financial grains and BI export sizes. The pipeline additionally compares SQL/Pandas results for delivered orders, revenue, average order value, buyers, repeat rates, complete-month growth, customer segments and daily, yearly, state, city, category and tender rollups. Foreign key checks returned no violations. All BI CSVs were read back and compared to the in-memory export model.

Integration tests skip on a fresh checkout until you generate the data. To reproduce the full checks, run the pipeline before Pytest. Desktop-side visual and DAX checks still require Windows Power BI Desktop. [Run metrics](../outputs/reports/metrics.json) · [Quality report](../outputs/reports/data_quality.json) · [Desktop acceptance checks](../dashboard/README.md)
