# Commerce Analytics web dashboard

The browser entry point is `website/index.html`. The dashboard uses HTML, CSS, JavaScript, and a local copy of Chart.js 4.5.1. All pages and filters run on a static file server. The analytical Python pipeline, external requests, and a database are unnecessary at runtime.

## Preview

From the repository root, start a server that serves only `website/`:

```bash
python -m http.server 3000 --bind 127.0.0.1 --directory website
```

Open `http://127.0.0.1:3000/` on the machine running the server. On Windows use `py` in place of `python` if needed. Any other static server can serve the same directory. The filesystem `file://` URL cannot load browser modules and fetch the JSON reliably.

For a Codex Cloud session, use shared Chrome in the Cloud Desktop and open that URL there. A configured owner-only HTTP preview can also expose port 3000 to its owner. When using an HTTP preview, bind the server to `0.0.0.0` and select the configured port from the environment.

## Pages and filter scope

| Page | Data and interactions |
|---|---|
| Executive overview | Revenue, eligible orders, AOV, distinct buyers, repeat rate, monthly trend, and evidence-based insights. The date control changes merchandise revenue, orders, AOV and the chart. Full-extract buyer KPIs and insights keep their labeled scope. |
| Sales | The same purchase-month window controls the revenue KPIs, monthly chart and daily trend. Order statuses cover all recorded orders. Payment methods use full-extract recorded tender totals. |
| Products | Choose a category and rank reported products by merchandise revenue or units. Compare products in the chart and table. Category contribution uses full-extract merchandise revenue as its denominator. |
| Customers | The purchase-month window changes new and returning buyer activity. Frequency, historical spend, retention and RFM use their full or fixed cohort windows. The heatmap supports multiple follow-up horizons. |
| Regions | Choose a state or select a bar to update the region KPIs and the ranked city table. The comparison charts retain the leading states and highlight the selection. National buyer counts are distinct across all states. |
| Data & methodology | Definitions, denominator and grain notes, source attribution and filter scope. |

The month selection is shared across compatible pages during navigation. Category and geography use separate precomputed aggregates, so there is no combined date × product × geography filter. The dashboard supports keyboard-accessible controls and expandable chart data tables. Theme preference is stored locally in the browser.

## Data provenance

`data/analytics.json` is built by [the browser packager](../scripts/build_web_data.py) from existing validated outputs:

| Inputs under `outputs/` | Browser usage |
|---|---|
| `reports/metrics.json` | Reconciled executive totals and snapshot dates |
| `analysis/monthly.csv`, `analysis/daily.csv` | Revenue, eligible orders, and purchase trends |
| `sql/order_status.csv`, `analysis/payments.csv` | Status distribution and payment-method totals |
| `analysis/categories.csv`, `analysis/products.csv` | Category revenue, contribution, and anonymized product comparison |
| `sql/monthly_activity.csv`, `analysis/frequency.csv`, `analysis/customer_type.csv`, `analysis/segments.csv` | Buyer trends, frequency, spending and RFM |
| `analysis/cohort_counts.csv`, `analysis/cohort_retention.csv` | Cohort heatmap and the next-month numerator and denominator |
| `analysis/states.csv`, `analysis/cities.csv` | Delivery geography and distinct buyers |

The packager selects columns explicitly, replaces source product identifiers with display aliases, and excludes raw data, SQLite and row-level CSVs. Daily amounts for days with one to four eligible orders are withheld. The city table uses groups with at least five eligible orders, the product comparison uses aggregates with at least five units, and heatmap rows require five cohort buyers. These display rules leave the validated totals unchanged. The next-month figure still uses all cohorts with observable follow-up, yielding **421 of 87,213 buyers (0.48%)**.

Run `python scripts/build_web_data.py` only when updating the browser snapshot from existing validated reports. It uses the Python standard library and does not run the analytical pipeline. Keep the resulting JSON with the static files. Merchandise revenue excludes freight. Recorded payment value is measured separately. [Methodology](../docs/METHODOLOGY.md)

Olist published the Brazilian E-Commerce Public Dataset. The aggregate browser snapshot is adapted from the pinned educational mirror described in the [dataset documentation](../docs/DATASET_DOCUMENTATION.md), with attribution and [CC BY-NC-SA 4.0 terms](https://creativecommons.org/licenses/by-nc-sa/4.0/). Website code follows the repository license. Chart.js 4.5.1 is bundled with its [MIT notice](vendor/chart-LICENSE.md).

## Verification

With the preview running, install the optional Playwright test dependency into a local virtual environment, then run:

```bash
python -m pip install playwright
python -m playwright install chromium
python scripts/check_website.py
```

Use `--chromium /path/to/chromium` if using an existing Chromium installation. Use `--url` to target another preview origin or project subpath. The checks cover six routes, rendered charts, chart labels and data tables, reconciled executive values, date and category filters, ranking, region drill-down, tooltips, cohort controls, theme persistence, failed-load retry, and desktop/mobile widths.

## Future GitHub Pages deployment

Pages is a separate publishing decision. A private GitHub repository can still produce a public Pages site, and availability depends on the repository's plan and settings. Confirm the intended access before enabling Pages. If Pages is unavailable at the permitted access level, use the static local preview.

For an authorized future deployment, select **Settings → Pages → Build and deployment → Source → GitHub Actions**. Add a manually triggered workflow such as the example below. Serve the `website/` artifact rather than the repository root, then run it from the Actions tab when the approved access configuration is in place. The relative assets and hash navigation work under the Pages project subpath.

```yaml
name: Publish web dashboard
on:
  workflow_dispatch:
permissions:
  contents: read
  pages: write
  id-token: write
jobs:
  deploy:
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - uses: actions/checkout@v4
      - uses: actions/configure-pages@v5
      - uses: actions/upload-pages-artifact@v3
        with:
          path: website
      - id: deployment
        uses: actions/deploy-pages@v4
```
