import {clearCharts, makeChart} from "./charts.js";

const view = document.querySelector("#view");
const main = document.querySelector("main");
const routes = {
  overview: "Overview", sales: "Sales", products: "Products", customers: "Customers",
  regions: "Regions", methodology: "Data & methodology",
};
const state = {from: "", to: "", category: "", ranking: "revenue_cents", region: "", cohortAge: "12"};
let data;
let plots = [];

const currency = new Intl.NumberFormat("en-GB", {style: "currency", currency: "BRL"});
const compactCurrency = new Intl.NumberFormat("en-GB", {style: "currency", currency: "BRL", notation: "compact", maximumFractionDigits: 1});
const integer = new Intl.NumberFormat("en-GB");
const percent = new Intl.NumberFormat("en-GB", {style: "percent", minimumFractionDigits: 2, maximumFractionDigits: 2});
const dateLabel = new Intl.DateTimeFormat("en-GB", {day: "numeric", month: "short", year: "numeric", timeZone: "UTC"});
const monthLabel = new Intl.DateTimeFormat("en-GB", {month: "short", year: "2-digit", timeZone: "UTC"});
const money = cents => cents == null ? "—" : currency.format(cents / 100);
const axisMoney = cents => compactCurrency.format(cents / 100);
const count = value => value == null ? "—" : integer.format(value);
const pct = value => value == null ? "—" : percent.format(value);
const month = value => monthLabel.format(new Date(value + "-01T00:00:00Z"));
const date = value => dateLabel.format(new Date(value + "T00:00:00Z"));
const title = value => value.replaceAll("_", " ").replace(/\b\p{L}/gu, letter => letter.toUpperCase());
const methodName = value => ({boleto: "Boleto", credit_card: "Credit card", debit_card: "Debit card", voucher: "Voucher"}[value] ?? title(value));
const safe = value => String(value).replace(/[&<>"']/g, char => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[char]));
const sum = (rows, key) => rows.reduce((total, row) => total + row[key], 0);
const sorted = (rows, key) => [...rows].sort((left, right) => right[key] - left[key]);
const current = () => Object.hasOwn(routes, location.hash.slice(1)) ? location.hash.slice(1) : "overview";

function kpis(values, compact = false) {
  return '<div class="kpis' + (compact ? ' compact' : '') + '">' + values.map(([name, value, context]) =>
    '<article class="kpi"><h2 class="kpi-label">' + safe(name) + '</h2><strong class="kpi-value">' +
    safe(value) + '</strong><small>' + safe(context) + '</small></article>').join("") + "</div>";
}

function header(name, description, badge) {
  return '<div class="hero"><div><h1>' + safe(name) + '</h1><p>' + safe(description) +
    '</p></div>' + (badge ? '<div class="hero-badge"><span aria-hidden="true">◷</span>' + safe(badge) + '</div>' : "") + '</div>';
}

function select(key, label, values) {
  return '<label for="filter-' + key + '">' + safe(label) + '<select id="filter-' + key + '" data-filter="' + key + '">' +
    values.map(([value, text]) => '<option value="' + safe(value) + '"' + (state[key] === value ? ' selected' : '') + '>' + safe(text) + '</option>').join("") +
    '</select></label>';
}

function filters(controls, note, reset) {
  return '<div class="filters" aria-label="Chart filters">' + controls +
    (reset ? '<button class="button" type="button" data-reset="' + reset + '">Reset</button>' : '') +
    '<p class="filter-note">' + safe(note) + '</p></div>';
}

function monthsFilter(note) {
  const options = data.monthly.map(row => [row.month, month(row.month)]);
  return filters(select("from", "From month", options) + select("to", "To month", options), note, "dates");
}

function panel(name, note, content, classes = "") {
  return '<section class="panel ' + classes + '"><h2>' + safe(name) + '</h2>' +
    (note ? '<p>' + safe(note) + '</p>' : '') + content + '</section>';
}

function table(headers, rows, numeric = []) {
  const cells = (values, tag) => values.map((value, index) => '<' + tag +
    (tag === "th" ? ' scope="col"' : '') + (numeric.includes(index) ? ' class="num"' : '') + '>' +
    safe(value) + '</' + tag + '>').join("");
  return '<table><thead><tr>' + cells(headers, "th") + '</tr></thead><tbody>' +
    rows.map(row => '<tr>' + cells(row, "td") + '</tr>').join("") + '</tbody></table>';
}

function chart(id, name, note, spec, options = {}) {
  const valid = spec.series.some(series => series.data.some(value => value != null));
  if (!spec.labels.length || !valid) return panel(name, note, '<p class="empty">No data for this selection.</p>', options.classes);
  plots.push([id, spec]);
  const rows = spec.labels.map((label, index) => [label, ...spec.series.map(series => spec.format(series.data[index]))]);
  return panel(name, note,
    '<div class="plot ' + (options.height ?? '') + '"><canvas id="' + id + '" role="img" aria-label="' + safe(name) +
    '"></canvas></div><details class="data-details"><summary>View chart data</summary><div class="scroll chart-table" tabindex="0" aria-label="' +
    safe(name) + ' data">' + table([options.dimension ?? "Group", ...spec.series.map(series => series.label)], rows,
      spec.series.map((_, index) => index + 1)) + '</div></details>', options.classes);
}

function chartSpec(rows, {type = "bar", label, value, name, format = count, ...extra}) {
  return {type, labels: rows.map(label), series: [{label: name, data: rows.map(value)}], format, ...extra};
}

const range = () => data.monthly.filter(row => row.month >= state.from && row.month <= state.to);
const rangeText = () => month(state.from) + " – " + month(state.to);
const snapshotText = () => date(data.metrics.sales_start) + " – " + date(data.metrics.sales_end);

function salesKpis(rows) {
  const revenue = sum(rows, "revenue_cents");
  const orders = sum(rows, "orders");
  return [
    ["Merchandise revenue", money(revenue), rangeText()],
    ["Delivered orders", count(orders), rangeText()],
    ["Average order value", money(orders ? revenue / orders : null), "Merchandise per delivered order"],
  ];
}

function monthlyChart(rows, classes = "") {
  return chart("monthly", "Monthly merchandise revenue", "Eligible item sales by purchase month · BRL",
    chartSpec(rows, {type: "line", label: row => month(row.month), value: row => row.revenue_cents,
      name: "Merchandise revenue", format: money, axisFormat: axisMoney}), {classes, dimension: "Month"});
}

function overview() {
  const rows = range();
  const m = data.metrics;
  const leadingCategory = sorted(data.categories, "revenue_cents")[0];
  const leadingState = sorted(data.states, "revenue_cents")[0];
  const retention = data.next_month;
  const insightRows = [
    ["Regional concentration", "<strong>" + safe(states[leadingState.customer_state]) + "</strong> contributed <strong>" +
      pct(leadingState.revenue_cents / m.revenue_cents) + "</strong> of merchandise revenue."],
    ["Leading category", "<strong>" + safe(title(leadingCategory.category)) + "</strong> generated <strong>" +
      money(leadingCategory.revenue_cents) + "</strong> in merchandise revenue."],
    ["Next-month retention", "<strong>" + pct(retention.returning_buyers / retention.eligible_buyers) +
      "</strong> of eligible first-purchase cohort buyers ordered again the next month."],
  ];
  const insights = panel("Business insights", "Full extract", '<div class="insights">' +
    insightRows.map(([name, body]) => '<article class="insight"><h3>' + name + '</h3><p>' + body +
      '</p></article>').join("") + '</div>');
  return header("Executive overview", "Delivered sales and purchasing behavior across the Olist marketplace.", snapshotText()) +
    monthsFilter("Date filters apply to sales. Buyer metrics and insights use the full extract.") +
    kpis([...salesKpis(rows), ["Distinct buyers", count(m.customers), "Full extract"],
      ["Repeat purchase rate", pct(m.repeat_rate), count(m.repeat_customers) + " repeat buyers · full extract"]]) +
    '<div class="panel-grid overview-grid">' + monthlyChart(rows) + insights + '</div>';
}

function dailyRange() {
  const dayValues = new Map(data.daily.map(row => [row.date, row.revenue_cents]));
  const start = state.from + "-01" > data.metrics.sales_start ? state.from + "-01" : data.metrics.sales_start;
  const endExclusive = new Date(state.to + "-01T00:00:00Z");
  endExclusive.setUTCMonth(endExclusive.getUTCMonth() + 1);
  const rows = [];
  for (let day = new Date(start + "T00:00:00Z"); day < endExclusive; day.setUTCDate(day.getUTCDate() + 1)) {
    const key = day.toISOString().slice(0, 10);
    if (key > data.metrics.sales_end) break;
    rows.push({date: key, revenue: dayValues.has(key) ? dayValues.get(key) : 0});
  }
  return rows;
}

function sales() {
  const rows = range();
  const paymentRows = sorted(data.payments, "payment_cents");
  return header("Sales analytics", "Track merchandise sales, daily activity and recorded payment methods.", snapshotText()) +
    monthsFilter("Date filters apply to merchandise KPIs and trends.") + kpis(salesKpis(rows), true) +
    '<div class="panel-grid">' + monthlyChart(rows) +
    chart("daily", "Daily merchandise revenue", "Gaps indicate days with 1–4 eligible orders and withheld amounts.",
      chartSpec(dailyRange(), {type: "line", label: row => date(row.date), value: row => row.revenue,
        name: "Merchandise revenue", format: money, axisFormat: axisMoney}), {dimension: "Date"}) +
    chart("statuses", "Order status distribution", "All recorded orders · full extract",
      chartSpec(sorted(data.statuses, "orders"), {horizontal: true, label: row => title(row.order_status),
        value: row => row.orders, name: "Orders"}), {dimension: "Status", height: "short"}) +
    chart("payment", "Payment method analysis", money(data.metrics.payment_cents) + " in recorded tenders · full extract",
      chartSpec(paymentRows, {type: "doughnut", label: row => methodName(row.payment_type), value: row => row.payment_cents,
        name: "Recorded payment value", format: money}), {dimension: "Method", height: "short"}) + '</div>';
}

function products() {
  const categoryRows = sorted(data.categories.filter(row => !state.category || row.category === state.category), "revenue_cents");
  const productRows = sorted(data.products.filter(row => !state.category || row.category === state.category), state.ranking).slice(0, 10);
  const metric = state.ranking === "units" ? "Units" : "Merchandise revenue";
  const categoryFilter = select("category", "Category", [["", "All categories"], ...data.categories.map(row => [row.category, title(row.category)])]);
  const ranking = select("ranking", "Rank products by", [["revenue_cents", "Revenue"], ["units", "Units"]]);
  const revenue = sum(categoryRows, "revenue_cents");
  const comparison = productRows.length ? '<div class="scroll" tabindex="0" aria-label="Product comparisons">' +
    table(["Product", "Category", "Revenue", "Units"], productRows.map(row =>
      [row.label, title(row.category), money(row.revenue_cents), count(row.units)]), [2, 3]) + '</div>' :
    '<p class="empty">No products with at least five units in this category.</p>';
  return header("Product analytics", "Compare product performance and category contribution across the full extract.", snapshotText()) +
    filters(categoryFilter + ranking, "Revenue share uses the full merchandise total.", "products") +
    kpis([["Category revenue", money(revenue), state.category ? title(state.category) : "All categories"],
      ["Units sold", count(sum(categoryRows, "units")), "Delivered order item lines"],
      ["Portfolio contribution", pct(revenue / data.metrics.revenue_cents), "Share of full merchandise revenue"]], true) +
    '<div class="panel-grid">' +
    chart("product-ranking", "Top products", "Up to 10 products with five or more units · anonymized labels",
      chartSpec(productRows, {horizontal: true, label: row => row.label, value: row => row[state.ranking], name: metric,
        format: state.ranking === "units" ? count : money,
        axisFormat: state.ranking === "units" ? count : axisMoney}), {dimension: "Product", height: "tall"}) +
    chart("category-revenue", "Category revenue and contribution", "Leading categories by merchandise revenue · percent of total shown in labels",
      chartSpec(categoryRows.slice(0, 8), {horizontal: true,
        label: row => title(row.category) + " · " + pct(row.revenue_cents / data.metrics.revenue_cents),
        value: row => row.revenue_cents, name: "Merchandise revenue", format: money, axisFormat: axisMoney}),
      {dimension: "Category · contribution", height: "tall"}) +
    panel("Product comparison", "Same products and ranking as the chart", comparison, "span") + '</div>';
}

function cohortPanel() {
  const n = data.next_month;
  const ageCount = Math.min(Number(state.cohortAge) + 1, data.cohorts[0].rates.length);
  const headers = ["Cohort", "Buyers", ...Array.from({length: ageCount}, (_, age) => "M" + age)];
  const rows = data.cohorts.map(row => '<tr><th scope="row">' + safe(month(row.month)) + '</th><td>' +
    count(row.size) + '</td>' + row.rates.slice(0, ageCount).map(rate =>
      rate == null ? '<td class="na" aria-label="Not observable">—</td>' :
        '<td class="' + (rate >= 0.005 ? 'heat-high' : '') + '" style="--heat:' +
        Math.min(43, Math.round(rate * 4300)) + '%">' + pct(rate) + '</td>').join("") + '</tr>');
  return panel("Cohort retention heatmap", "Share of each first-purchase cohort with an eligible order in a later calendar month.",
    filters(select("cohortAge", "Show through", [["6", "Month 6"], ["12", "Month 12"], ["60", "All observed months"]]),
      pct(n.returning_buyers / n.eligible_buyers) + " next-month retention · " + count(n.returning_buyers) + " / " + count(n.eligible_buyers)) +
    '<div class="scroll" tabindex="0" aria-label="Cohort retention table"><table class="heatmap"><thead><tr>' +
    headers.map(label => '<th scope="col">' + label + '</th>').join("") + '</tr></thead><tbody>' + rows.join("") +
    '</tbody></table></div><p class="panel-note">M0 is the first purchase month. A dash marks an unobservable month. Color saturates at 1% beyond M0. Cohorts with fewer than five buyers are omitted from the heatmap.</p>', "span");
}

function customers() {
  const m = data.metrics;
  const n = data.next_month;
  const active = new Map(data.activity.map(row => [row.month, row]));
  const monthly = range().map(row => active.get(row.month) ?? {month: row.month, new_buyers: 0, returning_buyers: 0});
  return header("Customer analytics", "Understand first purchases, repeat buying, historical spend and retention.", snapshotText()) +
    monthsFilter("Date filters apply to monthly buyer activity.") +
    kpis([["Distinct buyers", count(m.customers), "Full extract"],
      ["Repeat buyers", count(m.repeat_customers), pct(m.repeat_rate) + " of full-extract buyers"],
      ["Next-month retention", pct(n.returning_buyers / n.eligible_buyers), count(n.returning_buyers) + " / " + count(n.eligible_buyers) + " observable cohort buyers"]], true) +
    '<div class="panel-grid">' +
    chart("buyer-activity", "New and returning buyers", "Distinct eligible buyers in each purchase month.",
      {type: "bar", stacked: true, labels: monthly.map(row => month(row.month)), format: count,
        series: [{label: "Newly observed", data: monthly.map(row => row.new_buyers)},
          {label: "Returning", data: monthly.map(row => row.returning_buyers)}]}, {dimension: "Month", classes: "span"}) +
    chart("frequency", "Purchase frequency", "Buyers by number of distinct eligible orders · full extract",
      chartSpec(data.frequency, {label: row => String(row.frequency), value: row => row.size, name: "Buyers"}),
      {dimension: "Orders per buyer", height: "short"}) +
    chart("spending", "Historical spend per buyer", "Mean merchandise spend by purchase behavior · full extract",
      chartSpec(data.buyer_types, {label: row => row.name, value: row => row.mean_cents,
        name: "Spend per buyer", format: money, axisFormat: axisMoney}), {dimension: "Buyer type", height: "short"}) +
    chart("rfm", "RFM segmentation", "Recency, frequency and monetary segments · snapshot " + date(m.rfm_snapshot),
      chartSpec(sorted(data.segments, "size"), {horizontal: true, label: row => row.segment, value: row => row.size, name: "Buyers"}),
      {dimension: "Segment", classes: "span", height: "short"}) + cohortPanel() + '</div>';
}

const states = {
  AC:"Acre", AL:"Alagoas", AP:"Amapá", AM:"Amazonas", BA:"Bahia", CE:"Ceará", DF:"Distrito Federal",
  ES:"Espírito Santo", GO:"Goiás", MA:"Maranhão", MT:"Mato Grosso", MS:"Mato Grosso do Sul", MG:"Minas Gerais",
  PA:"Pará", PB:"Paraíba", PR:"Paraná", PE:"Pernambuco", PI:"Piauí", RJ:"Rio de Janeiro",
  RN:"Rio Grande do Norte", RS:"Rio Grande do Sul", RO:"Rondônia", RR:"Roraima", SC:"Santa Catarina",
  SP:"São Paulo", SE:"Sergipe", TO:"Tocantins",
};

function regions() {
  const m = data.metrics;
  const selected = data.states.find(row => row.customer_state === state.region);
  const statesByRevenue = sorted(data.states, "revenue_cents");
  const statesByCustomers = sorted(data.states, "customers");
  const cities = sorted(data.cities.filter(row => !state.region || row.customer_state === state.region), "revenue_cents").slice(0, 10);
  const scope = selected ? states[selected.customer_state] : "All states";
  const stateOptions = [["", "All states"], ...data.states.map(row => [row.customer_state, row.customer_state + " · " + states[row.customer_state]])];
  const setState = (rows, index) => {
    const code = rows[index].customer_state;
    state.region = state.region === code ? "" : code;
    refresh("filter-region");
  };
  function stateChart(id, name, rows, key, format, axisFormat) {
    return chart(id, name, "State comparison · select a bar to change the city view",
      {type: "bar", horizontal: true, labels: rows.map(row => row.customer_state), format, axisFormat,
        series: [{label: key === "customers" ? "Distinct buyers" : "Merchandise revenue", data: rows.map(row => row[key]),
          backgroundColor: rows.map(row => !selected || row.customer_state === state.region
            ? getComputedStyle(document.documentElement).getPropertyValue("--chart").trim() : "#8998b8")}],
        onSelect: index => setState(rows, index)}, {dimension: "Delivery state", height: "tall"});
  }
  // Show the leading states and keep the selected state visible even outside the top group.
  const leading = rows => selected && !rows.slice(0, 10).includes(selected)
    ? [...rows.slice(0, 9), selected] : rows.slice(0, 10);
  return header("Regional analytics", "Explore sales and buyer distribution by delivery destination.", snapshotText()) +
    filters(select("region", "Delivery state", stateOptions), "State selection updates the KPIs and city results.", "region") +
    kpis([["Merchandise revenue", money(selected?.revenue_cents ?? m.revenue_cents), scope],
      ["Delivered orders", count(selected?.orders ?? m.eligible_orders), scope],
      ["Distinct buyers", count(selected?.customers ?? m.customers), scope]], true) +
    '<div class="panel-grid">' + stateChart("state-revenue", "Leading states by revenue", leading(statesByRevenue), "revenue_cents", money, axisMoney) +
    stateChart("state-customers", "Leading states by distinct buyers", leading(statesByCustomers), "customers", count, count) +
    panel("City performance", scope + " · up to 10 cities with at least five eligible orders",
      cities.length ? '<div class="scroll" tabindex="0" aria-label="City performance results">' +
        table(["Delivery city", "State", "Revenue", "Orders", "Distinct buyers"], cities.map(row =>
          [title(row.customer_city), row.customer_state, money(row.revenue_cents), count(row.orders), count(row.customers)]),
        [2, 3, 4]) + '</div>' : '<p class="empty">No reportable cities for this selection.</p>', "span") + '</div>';
}

function methodology() {
  return header("Data & methodology", "Source, definitions and reporting scope.") + '<div class="panel-grid methodology">' +
    panel("Data source", "Brazilian E-Commerce Public Dataset by Olist", '<ul><li>Observed purchase dates: ' +
      safe(snapshotText()) + '.</li><li>Browser files contain derived aggregate results. Daily values for 1–4 orders and sparse city, product and cohort groups are omitted or withheld.</li>' +
      '<li><a href="https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce">Original Olist dataset</a> · ' +
      '<a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a></li></ul>') +
    panel("Sales and payments", "", '<ul><li><strong>Merchandise revenue</strong> sums item prices for delivered orders with a recorded item line, excluding freight.</li>' +
      '<li><strong>Average order value</strong> divides merchandise revenue by eligible distinct orders.</li>' +
      '<li><strong>Item freight</strong> is a separate total of ' + safe(money(data.metrics.freight_cents)) + '.</li>' +
      '<li><strong>Recorded payments</strong> sum eligible tender records by payment method. An order can have multiple tenders.</li>' +
      '<li><strong>Order status</strong> describes all recorded orders and is fixed to the extract.</li></ul>') +
    panel("Buyers and retention", "", '<ul><li><strong>Distinct buyers</strong> uses stable buyer identifiers before aggregation. Counts across months or geographies can overlap.</li>' +
      '<li><strong>Repeat purchase rate</strong> is the share of distinct eligible buyers with at least two distinct eligible orders over the full extract.</li>' +
      '<li><strong>Newly observed buyers</strong> are eligible buyers in their first observed purchase month. <strong>Returning buyers</strong> were first observed in an earlier month.</li>' +
      '<li><strong>Historical spend</strong> sums observed merchandise spend. <strong>RFM</strong> uses fixed recency, frequency and monetary bands as of ' +
      safe(date(data.metrics.rfm_snapshot)) + '.</li><li><strong>Next-month retention</strong> is the number of buyers from first-purchase cohorts who placed an eligible order in the next calendar month, divided by the cohort buyers with an observable next month.</li></ul>') +
    panel("Filters and interpretation", "", '<ul><li>Month filters apply to compatible sales and buyer-activity visuals. Fixed-scope buyer and payment figures stay labeled.</li>' +
      '<li>Category filters affect product and category results. State filters affect regional KPIs and the city list. The report uses precomputed aggregates at these separate grains.</li>' +
      '<li>Regional distinct buyer counts are calculated within each geography. The national total counts buyers across all states once.</li>' +
      '<li>Dates reflect purchases. Boundary months can be partial and later orders may be subject to fulfillment lag.</li></ul>') + '</div>';
}

const pages = {overview, sales, products, customers, regions, methodology};
function refresh(focusId) {
  const page = current();
  document.querySelector("#crumb").textContent = routes[page];
  document.title = routes[page] + " · Commerce Analytics";
  for (const link of document.querySelectorAll("nav a")) {
    if (link.hash === "#" + page) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  if (!data) return;
  clearCharts();
  plots = [];
  view.innerHTML = pages[page]();
  main.setAttribute("aria-busy", "false");
  for (const [id, spec] of plots) makeChart(id, spec);
  if (focusId) document.getElementById(focusId)?.focus({preventScroll: true});
}

function resetDates() {
  state.from = data.monthly[0].month;
  state.to = data.monthly.at(-1).month;
}

view.addEventListener("change", event => {
  const key = event.target.dataset.filter;
  if (!key) return;
  state[key] = event.target.value;
  if (key === "from" && state.from > state.to) state.to = state.from;
  if (key === "to" && state.to < state.from) state.from = state.to;
  refresh(event.target.id);
});
view.addEventListener("click", event => {
  if (event.target.id === "retry") load();
  const reset = event.target.dataset.reset;
  if (!reset) return;
  if (reset === "dates") resetDates();
  if (reset === "products") Object.assign(state, {category: "", ranking: "revenue_cents"});
  if (reset === "region") state.region = "";
  refresh({dates: "filter-from", products: "filter-category", region: "filter-region"}[reset]);
});

const menu = document.querySelector("#menu");
const sidebar = document.querySelector("#sidebar");
function toggleMenu(open) {
  sidebar.classList.toggle("open", open);
  menu.setAttribute("aria-expanded", String(open));
  menu.setAttribute("aria-label", open ? "Close navigation" : "Open navigation");
}
menu.addEventListener("click", () => {
  const open = menu.getAttribute("aria-expanded") === "false";
  toggleMenu(open);
  if (open) sidebar.querySelector("nav a[aria-current]")?.focus();
});
sidebar.addEventListener("click", event => {
  const link = event.target.closest("a");
  if (!link) return;
  const samePage = link.hash === location.hash;
  toggleMenu(false);
  if (samePage) main.focus({preventScroll: true});
});
document.querySelector(".skip").addEventListener("click", event => {
  event.preventDefault();
  main.focus();
});
document.addEventListener("keydown", event => {
  if (event.key === "Escape" && sidebar.classList.contains("open")) {
    toggleMenu(false);
    menu.focus();
  }
});
window.addEventListener("hashchange", () => {
  toggleMenu(false);
  refresh();
  window.scrollTo(0, 0);
  main.focus({preventScroll: true});
});

const theme = document.querySelector("#theme");
function setTheme(dark) {
  document.documentElement.dataset.theme = dark ? "dark" : "light";
  theme.setAttribute("aria-pressed", String(dark));
  document.querySelector("#theme-icon").textContent = dark ? "☀" : "☾";
  document.querySelector("#theme-text").textContent = dark ? "Light mode" : "Dark mode";
  refresh();
}
const storedTheme = localStorage.getItem("commerce-theme");
setTheme(storedTheme ? storedTheme === "dark" : window.matchMedia("(prefers-color-scheme: dark)").matches);
theme.addEventListener("click", () => {
  const dark = document.documentElement.dataset.theme !== "dark";
  localStorage.setItem("commerce-theme", dark ? "dark" : "light");
  setTheme(dark);
});

async function load() {
  main.setAttribute("aria-busy", "true");
  view.innerHTML = '<div class="state-box" role="status">Loading analytics…</div>';
  try {
    const response = await fetch("data/analytics.json");
    if (!response.ok) throw new Error("Analytics request failed");
    const snapshot = await response.json();
    if (!snapshot.metrics || !snapshot.monthly?.length || !snapshot.cohorts?.length || !window.Chart) {
      throw new Error("Invalid snapshot or missing chart support");
    }
    data = snapshot;
    resetDates();
    refresh();
  } catch {
    data = undefined;
    clearCharts();
    main.setAttribute("aria-busy", "false");
    view.innerHTML = '<div class="state-box" role="alert"><h1>Analytics unavailable</h1><p>Check that the website folder includes the dashboard data and Chart.js files.</p><button class="button" id="retry" type="button">Try again</button></div>';
  }
}

load();
