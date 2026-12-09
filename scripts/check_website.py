"""Optional browser smoke checks. Requires Playwright and a running static preview."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = json.loads((ROOT / "website/data/analytics.json").read_text(encoding="utf-8"))
METRICS = json.loads((ROOT / "outputs/reports/metrics.json").read_text(encoding="utf-8"))
PAGES = {
    "Overview": ("Executive overview", 1),
    "Sales": ("Sales analytics", 4),
    "Products": ("Product analytics", 2),
    "Customers": ("Customer analytics", 4),
    "Regions": ("Regional analytics", 2),
    "Data & methodology": ("Data & methodology", 0),
}


def no_overflow(page):
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), page.url
    assert page.locator(".kpi-value").evaluate_all(
        "values => values.every(value => value.scrollWidth <= value.clientWidth)"
    ), page.url


def page_ready(page, nav):
    heading, canvas_count = PAGES[nav]
    expect(page.get_by_role("heading", name=heading, exact=True)).to_be_visible()
    route = {"Data & methodology": "methodology"}.get(nav, nav.lower())
    expect(page.locator("nav a[aria-current='page']")).to_have_attribute("href", "#" + route)
    expect(page.locator("canvas")).to_have_count(canvas_count)
    assert page.locator("canvas").evaluate_all(
        "canvases => canvases.every(canvas => Chart.getChart(canvas) && canvas.width > 0)"
    )
    no_overflow(page)


def kpi(page, label, expected):
    marker = page.locator(".kpi").filter(has=page.get_by_role("heading", name=label, exact=True))
    expect(marker.locator(".kpi-value")).to_have_text(expected)


def desktop(browser, url, errors):
    page = browser.new_page(viewport={"width": 1440, "height": 960}, color_scheme="light")
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("console", lambda entry: errors.append(entry.text) if entry.type == "error" else None)
    page.goto(url)
    page_ready(page, "Overview")
    kpi(page, "Merchandise revenue", f"R${METRICS['revenue_cents'] / 100:,.2f}")
    kpi(page, "Delivered orders", f"{METRICS['eligible_orders']:,}")
    kpi(page, "Average order value", f"R${METRICS['average_order_brl']:,.2f}")
    kpi(page, "Distinct buyers", f"{METRICS['customers']:,}")
    kpi(page, "Repeat purchase rate", f"{METRICS['repeat_rate']:.2%}")
    assert page.locator("#monthly").evaluate(
        "canvas => Chart.getChart(canvas).scales.x.ticks.some(tick => /[a-z]/i.test(tick.label))"
    )
    page.get_by_text("View chart data", exact=True).click()
    expect(page.get_by_role("cell", name="R$838,576.64")).to_be_visible()
    page.locator("#filter-from").select_option("2018-08")
    kpi(page, "Merchandise revenue", "R$838,576.64")
    kpi(page, "Delivered orders", "6,351")
    kpi(page, "Average order value", "R$132.04")
    kpi(page, "Distinct buyers", "93,358")
    page.locator("#filter-to").select_option("2016-11")
    expect(page.locator("#filter-from")).to_have_value("2016-11")
    kpi(page, "Delivered orders", "0")
    kpi(page, "Average order value", "—")
    page.locator("#filter-from").select_option("2018-08")
    page.locator("nav").get_by_role("link", name="Sales", exact=False).click()
    page_ready(page, "Sales")
    page.get_by_role("link", name="Skip to dashboard").focus()
    page.keyboard.press("Enter")
    expect(page.locator("main")).to_be_focused()
    page_ready(page, "Sales")
    expect(page.locator("#filter-from")).to_have_value("2018-08")
    assert page.locator("#daily").evaluate("canvas => Chart.getChart(canvas).data.labels.length") == 29
    assert page.locator("#payment").evaluate(
        "canvas => Chart.getChart(canvas).data.datasets[0].data.reduce((a,b) => a+b, 0)"
    ) == METRICS["payment_cents"]
    assert page.locator("#statuses").evaluate(
        "canvas => Chart.getChart(canvas).data.datasets[0].data.reduce((a,b) => a+b, 0)"
    ) == METRICS["orders_all_statuses"]
    page.get_by_role("button", name="Reset").click()
    kpi(page, "Delivered orders", "96,478")
    page.locator("nav").get_by_role("link", name="Products", exact=False).click()
    page_ready(page, "Products")
    page.locator("#filter-ranking").select_option("units")
    assert page.locator("#product-ranking").evaluate(
        "canvas => Chart.getChart(canvas).data.datasets[0].data[0]"
    ) == 520
    page.locator("#filter-category").select_option("health_beauty")
    kpi(page, "Category revenue", "R$1,233,131.72")
    kpi(page, "Portfolio contribution", "9.33%")
    empty_category = next(row["category"] for row in SNAPSHOT["categories"]
                          if all(row["category"] != product["category"] for product in SNAPSHOT["products"]))
    page.locator("#filter-category").select_option(empty_category)
    expect(page.get_by_text("No products with at least five units in this category.")).to_be_visible()
    page.get_by_role("button", name="Reset").click()
    page_ready(page, "Products")
    page.locator("nav").get_by_role("link", name="Customers", exact=False).click()
    page_ready(page, "Customers")
    kpi(page, "Next-month retention", "0.48%")
    expect(page.get_by_text("421 / 87,213 observable cohort buyers")).to_be_visible()
    page.locator("#filter-from").select_option("2018-08")
    assert page.locator("#buyer-activity").evaluate(
        "canvas => Chart.getChart(canvas).data.datasets.map(dataset => dataset.data[0])"
    ) == [6144, 166]
    page.locator("#filter-cohortAge").select_option("6")
    expect(page.locator(".heatmap thead th")).to_have_count(9)
    page.locator("#filter-cohortAge").select_option("60")
    expect(page.locator(".heatmap thead th")).to_have_count(25)
    no_overflow(page)
    page.locator("nav").get_by_role("link", name="Regions", exact=False).click()
    page_ready(page, "Regions")
    canvas = page.locator("#state-revenue")
    bar = canvas.evaluate("canvas => Chart.getChart(canvas).getDatasetMeta(0).data[0].getCenterPoint()")
    canvas.hover(position=bar)
    assert canvas.evaluate("canvas => Chart.getChart(canvas).getActiveElements().length") > 0
    canvas.click(position=bar)
    expect(page.locator("#filter-region")).to_have_value("SP")
    kpi(page, "Merchandise revenue", "R$5,067,633.16")
    kpi(page, "Distinct buyers", "39,156")
    expect(page.get_by_role("cell", name="Sao Paulo", exact=True)).to_be_visible()
    page.locator("#filter-region").select_option("RJ")
    kpi(page, "Merchandise revenue", "R$1,759,651.13")
    page.get_by_role("button", name="Reset").click()
    kpi(page, "Distinct buyers", "93,358")
    page.locator("nav").get_by_role("link", name="Data & methodology", exact=False).click()
    page_ready(page, "Data & methodology")
    expect(page.get_by_role("link", name="Original Olist dataset")).to_have_attribute("href", "https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce")
    page.go_back()
    page_ready(page, "Regions")
    page.get_by_role("button", name="Dark mode").click()
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    page.reload()
    page_ready(page, "Regions")
    expect(page.get_by_role("button", name="Light mode")).to_be_visible()
    page.get_by_role("button", name="Light mode").click()
    expect(page.locator("html")).to_have_attribute("data-theme", "light")
    page.set_viewport_size({"width": 1024, "height": 768})
    page.locator("nav").get_by_role("link", name="Overview", exact=True).click()
    page_ready(page, "Overview")
    page.close()


def mobile(browser, url, errors):
    page = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("console", lambda entry: errors.append(entry.text) if entry.type == "error" else None)
    page.goto(url)
    page_ready(page, "Overview")
    for nav in ["Sales", "Products", "Customers", "Regions", "Data & methodology", "Overview"]:
        page.get_by_role("button", name="Open navigation").click()
        page.locator("nav").get_by_role("link", name=nav, exact=False).click()
        page_ready(page, nav)
        expect(page.get_by_role("button", name="Open navigation")).to_have_attribute("aria-expanded", "false")
    page.set_viewport_size({"width": 320, "height": 760})
    no_overflow(page)
    page.close()


def failure_recovery(browser, url):
    page = browser.new_page()
    page.route("**/data/analytics.json", lambda route: route.fulfill(status=503), times=1)
    page.goto(url)
    expect(page.get_by_role("heading", name="Analytics unavailable")).to_be_visible()
    page.get_by_role("button", name="Try again").click()
    page_ready(page, "Overview")
    page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:3000/")
    parser.add_argument("--chromium", help="Path to a system Chromium executable")
    arguments = parser.parse_args()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=arguments.chromium)
        errors = []
        desktop(browser, arguments.url, errors)
        mobile(browser, arguments.url, errors)
        failure_recovery(browser, arguments.url)
        assert not errors, errors
    print("PASS: 6 routes, 13 canvases, KPI reconciliation, filters, tooltips, responsive layouts, theme persistence and retry.")


if __name__ == "__main__":
    main()
