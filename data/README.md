# Working data

Run `python -m scripts.download_data` to fetch the nine pinned Olist CSVs into `data/raw/`. For official manual acquisition, download and unpack the [Olist Kaggle archive](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) into that directory and use `python -m scripts.download_data --manual`. Kaggle may require signing in or accepting its terms. The pinned teaching mirror was accessible without authentication in this execution.

`python -m scripts.run_pipeline` validates the registered hashes and headers, writes compressed cleaned CSVs and SQLite in `data/processed/`, and produces analysis and six Power BI CSVs under `outputs/`. Keep transaction-level files local. [Source and license](../docs/DATASET_DOCUMENTATION.md)
