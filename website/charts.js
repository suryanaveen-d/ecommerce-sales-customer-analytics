const charts = [];
const colors = ["#4b68e8", "#21a096", "#d58442", "#9567d1", "#5a9dd2", "#69833f", "#d36b94", "#8b9aaf"];

export function clearCharts() {
  for (const chart of charts.splice(0)) chart.destroy();
}

export function makeChart(id, spec) {
  const canvas = document.getElementById(id);
  if (!canvas) return;
  const css = getComputedStyle(document.documentElement);
  const varColor = name => css.getPropertyValue(name).trim();
  const horizontal = spec.type === "bar" && spec.horizontal;
  const radial = spec.type === "doughnut";
  const valueAxis = horizontal ? "x" : "y";
  const labelAxis = horizontal ? "y" : "x";
  const datasets = spec.series.map((series, index) => {
    const color = index ? varColor("--secondary") : varColor("--chart");
    const backgroundColor = radial ? colors : series.backgroundColor ?? (spec.type === "line"
      ? ({chart}) => {
        if (!chart.chartArea) return color + "22";
        const gradient = chart.ctx.createLinearGradient(0, chart.chartArea.top, 0, chart.chartArea.bottom);
        gradient.addColorStop(0, color + "44");
        gradient.addColorStop(1, color + "02");
        return gradient;
      }
      : color);
    return {
      label: series.label,
      data: series.data,
      backgroundColor,
      borderColor: radial ? varColor("--surface") : color,
      borderWidth: spec.type === "line" ? 2.4 : radial ? 2 : 0,
      borderRadius: spec.type === "bar" ? 4 : 0,
      maxBarThickness: horizontal ? 22 : 37,
      fill: spec.type === "line",
      pointRadius: spec.type === "line" && spec.labels.length < 40 ? 2.5 : 0,
      pointHoverRadius: 5,
      cubicInterpolationMode: "monotone",
    };
  });
  const scales = {
    [labelAxis]: {
      stacked: !!spec.stacked,
      ticks: {color: varColor("--muted"), maxRotation: 0, autoSkip: !horizontal,
        maxTicksLimit: horizontal ? undefined : 8, font: {size: horizontal ? 11 : 10},
        callback(value) {
          const label = this.getLabelForValue(value);
          if (horizontal && this.chart.width < 440 && label.length > 23) return label.slice(0, 22) + "…";
          return label;
        }},
      grid: {display: false},
      border: {display: false},
    },
    [valueAxis]: {
      beginAtZero: true,
      stacked: !!spec.stacked,
      ticks: {color: varColor("--muted"), maxTicksLimit: 6, font: {size: 10}, callback: spec.axisFormat ?? spec.format},
      grid: {color: varColor("--grid"), drawTicks: false},
      border: {display: false},
    },
  };
  charts.push(new window.Chart(canvas, {
    type: spec.type,
    data: {labels: spec.labels, datasets},
    options: {
      indexAxis: horizontal ? "y" : "x",
      responsive: true,
      maintainAspectRatio: false,
      color: varColor("--muted"),
      animation: false,
      interaction: {mode: "index", intersect: false, axis: horizontal ? "y" : "x"},
      onClick: spec.onSelect ? (_, elements) => {
        if (elements.length) spec.onSelect(elements[0].index);
      } : undefined,
      onHover: spec.onSelect ? (event, elements) => {
        event.native.target.style.cursor = elements.length ? "pointer" : "";
      } : undefined,
      scales: radial ? {} : scales,
      cutout: radial ? "64%" : undefined,
      plugins: {
        legend: {display: radial || datasets.length > 1, position: "bottom",
          labels: {usePointStyle: true, boxWidth: 8, padding: 12, font: {size: 11}}},
        tooltip: {
          callbacks: {
            label(context) {
              const value = context.raw;
              const label = radial ? context.label : context.dataset.label;
              return label + ": " + spec.format(value);
            },
          },
        },
      },
    },
  }));
}
