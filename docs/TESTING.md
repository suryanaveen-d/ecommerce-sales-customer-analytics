# Validation and observed execution

Executed on 9 December 2026 IST in Debian 13 with Python 3.12.14 and SQLite 3.53.1. Dependencies were installed in a workspace virtual environment. The run used genuine Olist records acquired from the pinned teaching mirror.

| Command | Observed outcome |
|---|---|
| `python -m scripts.download_data` | All nine CSVs downloaded and hashes recorded. |
| `python -m scripts.run_pipeline` | Nine cleaned tables, SQLite, 27 SQL outputs, RFM, cohorts, six validated BI exports and ten readable PNGs. |
| `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q` | 13 passed in 21.10 seconds, including the SQLite cohort cross-check added during final audit. |
| `python -m scripts.execute_notebooks` | All four notebooks executed with saved output. |
| `python -m scripts.run_pipeline --processed /workspace/work/final-repro/processed --output /workspace/work/final-repro/outputs` | Independent full run with the same raw manifest. Ten processed files and 59 pipeline outputs matched by SHA-256. |

The Pytest suite covers manifest/schema loading, leading-zero preservation, nullable timestamps, duplicate and missing-key behavior, exact and invalid monetary values, RFM thresholds, cohort observation boundaries, SQL integrity and query execution, financial grains and BI export sizes. The pipeline additionally compares SQL/Pandas results for delivered orders, revenue, average order value, buyers, repeat rates, complete-month growth, customer segments and daily, yearly, state, city, category and tender rollups. Foreign key checks returned no violations. All BI CSVs were read back and compared to the in-memory export model. During final audit, an independent SQLite calculation checked order eligibility, order and customer counts, repeat buyers, merchandise, freight, recorded payments and 254 observable cohort cells. All values matched. A fresh mirror download matched the committed hashes for all nine input files.

Integration tests skip on a fresh checkout until you generate the data. To reproduce the full checks, run the pipeline before Pytest. Desktop-side visual and DAX checks still require Windows Power BI Desktop. [Run metrics](../outputs/reports/metrics.json) · [Quality report](../outputs/reports/data_quality.json) · [Desktop acceptance checks](../dashboard/README.md)
