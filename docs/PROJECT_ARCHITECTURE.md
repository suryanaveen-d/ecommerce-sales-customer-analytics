# Implementation and architecture

1. Inspect Python, SQLite, package availability, disk, checkout, Desktop availability and network.
2. Acquire the nine original-format files or register manual files. Snapshot source metadata and checksums.
3. Profile raw inputs, normalize values, validate row grains, and export a cleaned copy. Build SQLite in a temporary location and replace the previous database only after validation.
4. Compute Pandas facts, customer RFM, cohorts and summaries. Execute the named SQL catalog and compare overlapping metrics across both implementations.
5. Validate Power BI CSV round trips and keys. Generate aggregate reports and PNGs. Execute the EDA notebooks.
6. Test calculated and persisted outputs, document findings and Power BI handoff, and prepare the checkout for GitHub.

```mermaid
flowchart LR
    Raw[Olist CSVs] --> Prep[Profile and validate with Pandas]
    Prep --> Clean[Cleaned CSVs]
    Prep --> DB[SQLite tables and views]
    Prep --> Analysis[Sales, RFM and cohorts]
    DB --> Check[SQL and Python reconciliation]
    Analysis --> Check
    Check --> Charts[Reports, PNGs and notebooks]
    Check --> BI[Power BI CSVs]
```

| Directory | Responsibility |
|---|---|
| src | CSV contracts, auditing, SQLite, analysis, reconciliation, charting and export |
| scripts | Download/register, run pipeline, execute notebooks |
| sql | Views, data quality queries and business SQL catalog |
| tests | Fast unit tests and generated-artifact integration tests |
| data | Acquisition instructions, ignored raw and cleaned files |
| outputs | Trackable aggregate evidence and charts, with transaction outputs ignored |
| dashboard | Power BI model, DAX, five-page layout and acceptance sequence |
