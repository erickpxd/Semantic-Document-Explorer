import {
  formatInteger,
  formatLabel,
  formatMetric,
  formatModelName,
  formatSource,
  formatStrategy,
  getStatus,
} from "/dashboard-assets/js/api.js";

export const palette = [
  "#2f7d44",
  "#4a9c58",
  "#70b27d",
  "#1f6d3b",
  "#8bc994",
  "#5aa267",
  "#2a5f37",
  "#9ad4a2",
];

export async function bootstrapPage(pageName) {
  setActiveNav(pageName);
  return refreshSidebarStatus();
}

export async function refreshSidebarStatus() {
  const status = await getStatus();
  renderSidebarStatus(status);
  return status;
}

export function setPageMessage(message, tone = "default") {
  const banner = document.getElementById("page-message");

  if (!banner) {
    return;
  }

  banner.className = `banner banner-${tone}`;
  banner.innerHTML = message;
}

export function setPageLoading(loading, title, text) {
  const overlay = document.getElementById("loading-overlay");
  const titleNode = document.getElementById("loading-title");
  const textNode = document.getElementById("loading-text");

  if (!overlay || !titleNode || !textNode) {
    return;
  }

  overlay.classList.toggle("active", loading);
  titleNode.textContent = title || "Processing";
  textNode.textContent = text || "Please wait while the data loads.";
}

export function setButtonLoading(button, loading, loadingLabel) {
  if (!button) {
    return;
  }

  if (!button.dataset.labelDefault) {
    button.dataset.labelDefault = button.textContent || "";
  }

  button.disabled = loading;
  button.textContent = loading ? loadingLabel : button.dataset.labelDefault;
}

export function renderInfoCards(target, cards) {
  target.innerHTML = "";

  cards.forEach((card) => {
    const element = document.createElement("div");
    element.className = "info-card";
    const label = document.createElement("span");
    label.textContent = card.label;
    const value = document.createElement("strong");
    value.textContent = card.value;
    element.appendChild(label);
    element.appendChild(value);

    if (card.helper) {
      const helper = document.createElement("small");
      helper.textContent = card.helper;
      element.appendChild(helper);
    }

    target.appendChild(element);
  });
}

export function renderSidebarStatus(status) {
  setNodeText("shell-state", status.indexed ? "Indexed" : "Not Indexed");
  setNodeText("shell-docs", formatInteger(status.documents_loaded));
  setNodeText("shell-chunks", formatInteger(status.chunks_loaded));
  setNodeText("shell-model", status.model_name);
  setNodeText("shell-vector-store", status.vector_store_path);

  const sourcesTarget = document.getElementById("shell-sources");

  if (sourcesTarget) {
    const sources = status.document_sources || [];
    sourcesTarget.innerHTML = "";

    if (sources.length === 0) {
      sourcesTarget.innerHTML = "<li>No indexed file yet.</li>";
    } else {
      sources.forEach((source) => {
        const item = document.createElement("li");
        item.textContent = formatSource(source);
        sourcesTarget.appendChild(item);
      });
    }
  }

  const analysesTarget = document.getElementById("shell-analyses");

  if (analysesTarget) {
    analysesTarget.innerHTML = "";
    const analyses = status.available_analyses || [];

    if (analyses.length === 0) {
      analysesTarget.innerHTML = "<span class='chip'>none</span>";
      return;
    }

    analyses.forEach((name) => {
      const chip = document.createElement("span");
      chip.className = "chip";
      chip.textContent = formatLabel(name);
      analysesTarget.appendChild(chip);
    });
  }
}

export function renderExpandableCards(target, items, renderItem, options) {
  const {
    emptyTitle = "No Data",
    emptyText = "Nothing to display.",
    limit = 5,
  } = options;
  target.innerHTML = "";

  if (!items || items.length === 0) {
    target.appendChild(createEmptyCard(emptyTitle, emptyText));
    return;
  }

  const expanded = target.dataset.expanded === "true";
  const visibleItems = expanded ? items : items.slice(0, limit);

  visibleItems.forEach((item) => {
    const card = document.createElement("article");
    card.className = "result-card";
    card.innerHTML = renderItem(item);
    target.appendChild(card);
  });

  if (items.length > limit) {
    const toggle = document.createElement("button");
    toggle.className = "ghost-button";
    toggle.textContent = expanded
      ? "Show Less"
      : `Show More (${items.length - limit} more)`;
    toggle.addEventListener("click", () => {
      target.dataset.expanded = expanded ? "false" : "true";
      renderExpandableCards(target, items, renderItem, options);
    });
    target.appendChild(toggle);
  }
}

export function drawScatterPlot(svg, points, clusters, onSelect) {
  svg.innerHTML = "";

  if (!points || points.length === 0) {
    return;
  }

  const width = Number(svg.getAttribute("viewBox").split(" ")[2]);
  const height = Number(svg.getAttribute("viewBox").split(" ")[3]);
  const padding = 34;

  const xs = points.map((point) => point.x);
  const ys = points.map((point) => point.y);
  const minX = Math.min(...xs);
  const maxX = Math.max(...xs);
  const minY = Math.min(...ys);
  const maxY = Math.max(...ys);
  const xSpan = maxX - minX || 1;
  const ySpan = maxY - minY || 1;

  for (let step = 1; step <= 4; step += 1) {
    const vertical = createSvgNode("line", {
      x1: padding + ((width - padding * 2) / 5) * step,
      x2: padding + ((width - padding * 2) / 5) * step,
      y1: padding / 2,
      y2: height - padding / 2,
      stroke: "rgba(23,50,32,0.08)",
    });
    svg.appendChild(vertical);

    const horizontal = createSvgNode("line", {
      x1: padding / 2,
      x2: width - padding / 2,
      y1: padding + ((height - padding * 2) / 5) * step,
      y2: padding + ((height - padding * 2) / 5) * step,
      stroke: "rgba(23,50,32,0.08)",
    });
    svg.appendChild(horizontal);
  }

  points.forEach((point) => {
    const circle = createSvgNode("circle", {
      cx: padding + ((point.x - minX) / xSpan) * (width - padding * 2),
      cy: height - padding - ((point.y - minY) / ySpan) * (height - padding * 2),
      r: 7,
      fill: palette[point.cluster_id % palette.length],
      stroke: "#ffffff",
      "stroke-width": 2,
    });
    circle.style.cursor = "pointer";
    circle.addEventListener("click", () => onSelect(point));
    svg.appendChild(circle);
  });
}

export function renderLegend(target, clusters) {
  target.innerHTML = "";

  if (!clusters || clusters.length === 0) {
    target.innerHTML = "<p>No topics available.</p>";
    return;
  }

  clusters.slice(0, 6).forEach((cluster) => {
    const row = document.createElement("div");
    row.className = "legend-row";
    const dot = document.createElement("span");
    dot.className = "legend-dot";
    dot.style.background = palette[cluster.cluster_id % palette.length];

    const label = document.createElement("span");
    label.textContent = cluster.cluster_name;

    row.appendChild(dot);
    row.appendChild(label);
    target.appendChild(row);
  });
}

export function renderQualitySummary(target, qualityPayload) {
  const evaluation = qualityPayload?.evaluation;
  const distribution = qualityPayload?.label_distribution || {};

  const cards = evaluation
    ? [
        ["Acuracia", formatMetric(evaluation.accuracy)],
        ["Precision", formatMetric(evaluation.precision)],
        ["Recall", formatMetric(evaluation.recall)],
        ["F1 Score", formatMetric(evaluation.f1_score)],
      ]
    : [
        ["Model", formatModelName(qualityPayload?.model_name || "Regressao Logistica")],
        ["Strategy", formatStrategy(qualityPayload?.strategy || "undefined")],
        ["Classes", formatInteger(Object.keys(distribution).length)],
        ["Items", formatInteger(qualityPayload?.items?.length || 0)],
      ];

  renderInfoCards(
    target,
    cards.map(([label, value]) => ({ label, value })),
  );
}

export function drawMetricBars(svg, evaluation) {
  svg.innerHTML = "";

  if (!evaluation) {
    return false;
  }

  const metrics = [
    ["Accuracy", evaluation.accuracy],
    ["Precision", evaluation.precision],
    ["Recall", evaluation.recall],
    ["F1 Score", evaluation.f1_score],
  ];
  const width = Number(svg.getAttribute("viewBox").split(" ")[2]);
  const height = Number(svg.getAttribute("viewBox").split(" ")[3]);
  const padding = 34;
  const barWidth = (width - padding * 2) / metrics.length - 18;

  metrics.forEach(([label, value], index) => {
    const x = padding + index * (barWidth + 18) + 9;
    const barHeight = value * (height - padding * 2);
    const y = height - padding - barHeight;

    svg.appendChild(
      createSvgNode("rect", {
        x,
        y,
        width: barWidth,
        height: barHeight,
        rx: 12,
        fill: palette[index % palette.length],
      }),
    );
    svg.appendChild(
      createTextNode(x + barWidth / 2, y - 10, formatMetric(value), {
        "text-anchor": "middle",
      }),
    );
    svg.appendChild(
      createTextNode(x + barWidth / 2, height - 14, label, {
        "text-anchor": "middle",
      }),
    );
  });

  return true;
}

export function drawDistribution(svg, distribution) {
  svg.innerHTML = "";
  const entries = Object.entries(distribution || {});

  if (entries.length === 0) {
    return false;
  }

  if (entries.length === 1) {
    drawSingleDistribution(svg, entries[0]);
    return true;
  }

  const width = Number(svg.getAttribute("viewBox").split(" ")[2]);
  const height = Number(svg.getAttribute("viewBox").split(" ")[3]);
  const padding = 34;
  const maxValue = Math.max(...entries.map(([, count]) => count), 1);
  const barWidth = (width - padding * 2) / entries.length - 18;

  entries.forEach(([label, count], index) => {
    const x = padding + index * (barWidth + 18) + 9;
    const barHeight = (count / maxValue) * (height - padding * 2);
    const y = height - padding - barHeight;

    svg.appendChild(
      createSvgNode("rect", {
        x,
        y,
        width: barWidth,
        height: barHeight,
        rx: 12,
        fill: palette[index % palette.length],
      }),
    );
    svg.appendChild(
      createTextNode(x + barWidth / 2, y - 10, formatInteger(count), {
        "text-anchor": "middle",
      }),
    );
    svg.appendChild(
      createTextNode(x + barWidth / 2, height - 14, formatLabel(label), {
        "text-anchor": "middle",
      }),
    );
  });

  return true;
}

export function renderConfusionMatrix(target, labelsTarget, evaluation) {
  target.innerHTML = "";
  labelsTarget.textContent = "";

  if (!evaluation || !evaluation.confusion_matrix || !evaluation.class_labels) {
    return false;
  }

  const labels = evaluation.class_labels.map((label) => formatLabel(label));
  const matrix = evaluation.confusion_matrix;
  const maxValue = Math.max(...matrix.flat(), 1);

  labelsTarget.textContent = `Classes: ${labels.join(" | ")}`;

  const grid = document.createElement("div");
  grid.className = "matrix-grid";
  grid.style.gridTemplateColumns = `repeat(${matrix[0].length}, minmax(0, 1fr))`;

  matrix.forEach((row) => {
    row.forEach((value) => {
      const cell = document.createElement("div");
      cell.className = "matrix-cell";
      cell.style.background = `rgba(47,125,68,${0.2 + value / maxValue * 0.7})`;
      cell.textContent = formatInteger(value);
      grid.appendChild(cell);
    });
  });

  target.appendChild(grid);
  return true;
}

function drawSingleDistribution(svg, entry) {
  const [label, count] = entry;
  const width = Number(svg.getAttribute("viewBox").split(" ")[2]);
  const height = Number(svg.getAttribute("viewBox").split(" ")[3]);

  svg.appendChild(
    createSvgNode("rect", {
      x: 24,
      y: 22,
      width: width - 48,
      height: height - 44,
      rx: 24,
      fill: "rgba(47,125,68,0.08)",
    }),
  );
  svg.appendChild(
    createTextNode(48, 58, "Current Classification Result", {
      "font-size": 16,
      "font-weight": 700,
      fill: "rgba(23,50,32,0.85)",
    }),
  );
  svg.appendChild(
    createTextNode(48, 102, formatLabel(label), {
      "font-size": 28,
      "font-weight": 700,
      fill: "rgba(23,50,32,0.95)",
    }),
  );
  svg.appendChild(
    createTextNode(48, 130, "All items remained in the same class.", {
      "font-size": 15,
      fill: "rgba(23,50,32,0.62)",
    }),
  );
  svg.appendChild(
    createSvgNode("rect", {
      x: 48,
      y: 154,
      width: 136,
      height: 58,
      rx: 16,
      fill: "rgba(255,255,255,0.94)",
    }),
  );
  svg.appendChild(
    createTextNode(68, 186, formatInteger(count), {
      "font-size": 24,
      "font-weight": 700,
      fill: "rgba(23,50,32,0.92)",
    }),
  );
  svg.appendChild(
    createTextNode(68, 205, "predicted items", {
      "font-size": 12,
      fill: "rgba(23,50,32,0.56)",
    }),
  );
  svg.appendChild(
    createSvgNode("rect", {
      x: 206,
      y: 154,
      width: 136,
      height: 58,
      rx: 16,
      fill: "rgba(255,255,255,0.94)",
    }),
  );
  svg.appendChild(
    createTextNode(226, 186, "100%", {
      "font-size": 24,
      "font-weight": 700,
      fill: "rgba(23,50,32,0.92)",
    }),
  );
  svg.appendChild(
    createTextNode(226, 205, "of the set", {
      "font-size": 12,
      fill: "rgba(23,50,32,0.56)",
    }),
  );
  svg.appendChild(
    createTextNode(386, 154, "Current distribution", {
      "font-size": 13,
      fill: "rgba(23,50,32,0.62)",
    }),
  );
  svg.appendChild(
    createSvgNode("rect", {
      x: 386,
      y: 168,
      width: 300,
      height: 18,
      rx: 9,
      fill: "rgba(47,125,68,0.12)",
    }),
  );
  svg.appendChild(
    createSvgNode("rect", {
      x: 386,
      y: 168,
      width: 300,
      height: 18,
      rx: 9,
      fill: palette[0],
    }),
  );
  svg.appendChild(
    createSvgNode("rect", {
      x: 386,
      y: 198,
      width: 300,
      height: 44,
      rx: 16,
      fill: "rgba(255,255,255,0.94)",
    }),
  );
  svg.appendChild(
    createTextNode(406, 224, "There is no class comparison in this scenario.", {
      "font-size": 14,
      fill: "rgba(23,50,32,0.68)",
    }),
  );
}

export function setNodeText(id, value) {
  const node = document.getElementById(id);

  if (node) {
    node.textContent = value;
  }
}

export function createEmptyCard(title, text) {
  const card = document.createElement("article");
  card.className = "empty-card";
  const titleNode = document.createElement("strong");
  titleNode.textContent = title;
  const textNode = document.createElement("p");
  textNode.textContent = text;

  card.appendChild(titleNode);
  card.appendChild(textNode);
  return card;
}

export function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function setActiveNav(pageName) {
  document.querySelectorAll("[data-nav]").forEach((link) => {
    link.classList.toggle("active", link.dataset.nav === pageName);
  });
}

function createSvgNode(tag, attributes) {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  Object.entries(attributes).forEach(([key, value]) => {
    node.setAttribute(key, value);
  });
  return node;
}

function createTextNode(x, y, text, attributes = {}) {
  const node = createSvgNode("text", {
    x,
    y,
    fill: "rgba(23,50,32,0.7)",
    "font-size": 13,
    ...attributes,
  });
  node.textContent = text;
  return node;
}
