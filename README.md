# E-Commerce Sales & Customer Behaviour Analytics Platform

This project turns nine real Olist marketplace tables into audited merchandise metrics, customer cohorts, a SQLite query library and a Power BI reporting model. It answers which categories and regions drive sales, how sales change, and how often observed buyers return.

| KPI | Observed result |
|---|---:|
| Merchandise revenue | BRL 13,221,498.11 |
| Delivered orders with items | 96,478 |
| Distinct buyers | 93,358 |
| Average order value | BRL 137.04 |
| Repeat purchase rate | 3.00% |

Merchandise KPIs use delivered orders with item lines. Revenue excludes freight. Recorded payments are measured separately. [Methodology](docs/METHODOLOGY.md) · [Validated totals](outputs/reports/metrics.json)

## Reproduce the analysis

Install Python 3.12. In VS Code, select the project environment as your interpreter and notebook kernel.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m scripts.download_data
python -m scripts.run_pipeline
python -m pytest -q
python -m scripts.execute_notebooks
```

On Windows PowerShell, activate with `.\.venv\Scripts\Activate.ps1`. If the mirror is unavailable, extract publisher CSVs into `data/raw/` and register with `python -m scripts.download_data --manual`. Allow at least 1 GB of disk for data, outputs and the Python environment. [Data acquisition](data/README.md)

## Repository map

| Location | Contents |
|---|---|
| `src/`, `scripts/` | Python, Pandas and NumPy pipeline, acquisition and notebook commands |
| `sql/` | SQLite views, quality checks and 27 analytical queries |
| `notebooks/` | Executed source, cleaning, sales and customer notebooks |
| `outputs/charts/`, `outputs/reports/` | Matplotlib and Seaborn charts, metrics and execution evidence |
| `dashboard/` | Power BI CSV model, DAX and five-page build guide |
| `tests/` | Pytest unit and generated-artifact integration checks |
| `docs/` | Provenance, definitions, business findings and validation |

## Actual outputs

![Revenue by purchase month](outputs/charts/monthly.png)

![Retention by purchase cohort](outputs/charts/retention.png)

São Paulo state accounted for 38.33% of merchandise sales. Health & beauty led revenue by category. Across cohorts with an observable next month, 421 of 87,213 buyers returned that month. [Business insights](docs/BUSINESS_INSIGHTS.md)

## Browser dashboard

The interactive static dashboard includes Overview, Sales, Products, Customers, Regions and data methodology. From the repository root, run `python -m http.server 3000 --bind 127.0.0.1 --directory website` and open `http://127.0.0.1:3000/` on that machine. The committed aggregate snapshot and bundled Chart.js support a static preview without running the analytics pipeline. [Website guide](website/README.md)

## Power BI

The Cloud run generated and validated six Power BI-compatible CSVs. Windows Power BI Desktop is required to build the interactive report, test DAX and slicers in the application, and save a PBIX. [Dashboard guide](dashboard/README.md)

## Coverage and licensing

Eligible purchases span September 2016 through August 2018. Buyer histories are bounded by the extract, year totals include partial years, and the ending period can be affected by fulfillment lag. The dataset lacks the fields needed to measure margins, checkout conversion and refunds.

Olist published the Brazilian E-Commerce Public Dataset by Olist. This run used a pinned teaching mirror because Cloud Kaggle access returned HTTP 403. Raw data, SQLite and row-level exports stay in ignored local folders. Dataset and derived analysis follow CC BY-NC-SA 4.0 where applicable. Project code uses the repository's existing MIT license. [Source and usage terms](docs/DATASET_DOCUMENTATION.md) · [Project report](PROJECT_REPORT.md)
