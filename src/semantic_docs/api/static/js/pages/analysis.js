import {
  formatEvaluationMessage,
  formatInteger,
  formatLabel,
  formatMetric,
  formatModelName,
  formatSource,
  formatStrategy,
  getCachedAnalysis,
  runOverview,
} from "/dashboard-assets/js/api.js";
import {
  bootstrapPage,
  createEmptyCard,
  drawDistribution,
  drawMetricBars,
  drawScatterPlot,
  escapeHtml,
  refreshSidebarStatus,
  renderConfusionMatrix,
  renderExpandableCards,
  renderInfoCards,
  renderLegend,
  renderQualitySummary,
  setButtonLoading,
  setPageLoading,
  setPageMessage,
} from "/dashboard-assets/js/shared.js";

const queryInput = document.getElementById("analysis-query");
const minScoreInput = document.getElementById("analysis-min-score");
const analysisButton = document.getElementById("analysis-button");
const summaryTarget = document.getElementById("analysis-summary-cards");
const clusterPlot = document.getElementById("cluster-plot");
const clusterEmpty = document.getElementById("cluster-empty");
const clusterDetail = document.getElementById("cluster-detail");
const clusterLegend = document.getElementById("cluster-legend");
const qualityMetrics = document.getElementById("quality-metrics");
const metricChart = document.getElementById("metric-chart");
const metricEmpty = document.getElementById("metric-empty");
const matrixLabels = document.getElementById("matrix-labels");
const confusionMatrix = document.getElementById("confusion-matrix");
const qualityMessage = document.getElementById("quality-message");
const distributionChart = document.getElementById("distribution-chart");
const distributionEmpty = document.getElementById("distribution-empty");
const clusterList = document.getElementById("cluster-list");
const qualityList = document.getElementById("quality-list");
const anomalyList = document.getElementById("anomaly-list");
const overviewSearchList = document.getElementById("overview-search-list");

document.addEventListener("DOMContentLoaded", () => {
  void initializePage();
});

async function initializePage() {
  bindEvents();
  resetPage();
  setPageLoading(
    true,
    "Loading analysis",
    "The system is checking whether a consolidated overview is already saved on disk.",
  );

  try {
    await bootstrapPage("analysis");
    const payload = await getCachedAnalysis("overview");
    renderAnalysis(payload);
    setPageMessage(
      "Saved overview loaded automatically. The query in this field affects only the overview search block.",
      "success",
    );
  } catch (error) {
    resetPage();

    if (getErrorMessage(error) === "Analysis not available yet.") {
      setPageMessage(
        "There is no saved overview yet. After indexing a file, use the button on this page to consolidate clusters, quality, anomalies, and search.",
        "warning",
      );
    } else {
      setPageMessage(getErrorMessage(error), "error");
    }
  } finally {
    setPageLoading(false);
  }
}

function bindEvents() {
  analysisButton.addEventListener("click", () => {
    void handleAnalysis();
  });

  queryInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter") {
      event.preventDefault();
      void handleAnalysis();
    }
  });
}

async function handleAnalysis() {
  const query = queryInput.value.trim();
  const minScore = normalizeMinScore(minScoreInput.value);

  setButtonLoading(analysisButton, true, "Analyzing...");
  setPageLoading(
    true,
    "Building analysis",
    "Clusters, quality predictions, anomalies, and retrieval are being consolidated now.",
  );

  try {
    const payload = await runOverview(query || undefined, 8, minScore);
    renderAnalysis(payload);
    await refreshSidebarStatus();
    setPageMessage(
      `Query applied to the search block: <strong>${escapeHtml(payload.query || "no query")}</strong>. Only passages with a minimum similarity of <strong>${escapeHtml(minScore.toFixed(2))}</strong> were kept.`,
      "success",
    );
  } catch (error) {
    setPageMessage(getErrorMessage(error), "error");
  } finally {
    setButtonLoading(analysisButton, false, "Update overview");
    setPageLoading(false);
  }
}

function renderAnalysis(payload) {
  if (payload.query) {
    queryInput.value = payload.query;
  }

  if (payload.search_min_score !== undefined && payload.search_min_score !== null) {
    minScoreInput.value = Number(payload.search_min_score).toFixed(2);
  }

  renderSummary(payload);
  renderClusterSection(payload.clusters || {});
  renderQualitySection(payload.quality || {});
  renderAnomalies(payload.anomalies || []);
  renderOverviewSearch(payload.search || []);
}

function renderSummary(payload) {
  const clusterCount = payload.clusters?.cluster_count || 0;
  const silhouette = payload.clusters?.silhouette_score;
  const qualityItems = payload.quality?.items?.length || 0;
  const anomalies = payload.anomalies?.length || 0;
  const searchHits = payload.search?.length || 0;
  const appliedQuery = payload.query || "No saved query";
  const minScore = payload.search_min_score ?? normalizeMinScore(minScoreInput.value);

  renderInfoCards(summaryTarget, [
    {
        label: "Topics",
        value: formatInteger(clusterCount),
        helper:
          silhouette === null || silhouette === undefined
            ? "No silhouette score for the current set."
            : `Silhouette ${formatMetric(silhouette)}`,
      },
      {
        label: "Quality",
        value: formatInteger(qualityItems),
      helper: `Model: ${formatModelName(payload.quality?.model_name || "Regressao Logistica")}`,
      },
      {
        label: "Anomalies",
        value: formatInteger(anomalies),
      helper: "Latest contamination setting applied to the overview.",
      },
      {
      label: "Overview search",
      value: formatInteger(searchHits),
      helper: `Query: ${appliedQuery} | threshold ${Number(minScore).toFixed(2)}`,
    },
    {
      label: "Applied query",
      value: appliedQuery,
      helper: "This query changes only the retrieved passages below.",
    },
  ]);
}

function renderClusterSection(clusterPayload) {
  const points = clusterPayload.points || [];
  const clusters = clusterPayload.clusters || [];
  const hasPoints = points.length > 0;

  toggleOverlay(clusterEmpty, !hasPoints);
  clusterPlot.innerHTML = "";
  clusterLegend.innerHTML = "";

  if (!hasPoints) {
    clusterDetail.textContent = "Run the analysis to display the cluster map.";
    clusterList.innerHTML = "";
    clusterList.appendChild(
      createEmptyCard(
        "No clusters",
        "The full analysis must be executed to fill this section.",
      ),
    );
    return;
  }

  drawScatterPlot(clusterPlot, points, clusters, (point) => {
    clusterDetail.innerHTML = `
      <strong>${escapeHtml(point.cluster_name)}</strong><br />
      Source: ${escapeHtml(formatSource(point.source))}<br />
      Passage: ${escapeHtml(point.chunk_id ?? "-")}<br />
      Text: ${escapeHtml(point.text_preview)}
    `;
  });
  renderLegend(clusterLegend, clusters);

  clusterDetail.innerHTML = `
    <strong>${escapeHtml(clusters[0]?.cluster_name || "Selected topic")}</strong><br />
    Click any point to inspect the source, passage, and summarized text.
  `;

  renderExpandableCards(
    clusterList,
    clusters,
    (cluster) => `
      <strong>${escapeHtml(cluster.cluster_name)}</strong>
      <span>${escapeHtml(formatInteger(cluster.item_count))} grouped items</span>
      <span>Core terms: ${escapeHtml((cluster.top_terms || []).join(", ") || "not available")}</span>
      <span>Sources: ${escapeHtml((cluster.sources || []).map(formatSource).join(", ") || "not available")}</span>
      <p>${escapeHtml(cluster.representative_text || "Representative passage unavailable.")}</p>
    `,
    {
      emptyTitle: "No topics",
      emptyText: "There are no grouped topics for the current set.",
      limit: 5,
    },
  );
}

function renderQualitySection(qualityPayload) {
  const evaluation = qualityPayload.evaluation;
  const distribution = qualityPayload.label_distribution || {};
  const items = qualityPayload.items || [];
  const distributionLabels = Object.keys(distribution).length;

  renderQualitySummary(qualityMetrics, qualityPayload);

  const metricAvailable = drawMetricBars(metricChart, evaluation);
  toggleOverlay(metricEmpty, !metricAvailable);

  const matrixAvailable = renderConfusionMatrix(confusionMatrix, matrixLabels, evaluation);
  const distributionAvailable = drawDistribution(distributionChart, distribution);
  toggleOverlay(distributionEmpty, !distributionAvailable);

  qualityMessage.className = `banner ${evaluation ? "banner-success" : "banner-warning"}`;
  qualityMessage.innerHTML = `
    ${escapeHtml(formatModelName(qualityPayload.model_name || "Regressao Logistica"))} |
    ${escapeHtml(formatStrategy(qualityPayload.strategy || "indefinida"))} |
    predicted classes ${escapeHtml(formatInteger(distributionLabels))} |
    items ${escapeHtml(formatInteger(items.length))}.<br />
    ${escapeHtml(formatEvaluationMessage(qualityPayload.evaluation_message || "Evaluation not available yet."))}
  `;

  if (!matrixAvailable) {
    confusionMatrix.innerHTML = "";
    matrixLabels.textContent = "Confusion matrix unavailable for the current set.";
  }

  renderExpandableCards(
    qualityList,
    items,
    (item) => `
      <strong>${escapeHtml(formatLabel(item.predicted_label))}</strong>
      <span>Source: ${escapeHtml(formatSource(item.source))} | passage ${escapeHtml(item.chunk_id ?? "-")}</span>
      <span>Score ${escapeHtml(formatMetric(item.quality_score))} | confidence ${escapeHtml(formatMetric(item.confidence))}</span>
      <span>Reasons: ${escapeHtml((item.reasons || []).join(" | ") || "not provided")}</span>
      <p>${escapeHtml(item.text_preview || "")}</p>
    `,
    {
      emptyTitle: "No quality evaluation",
      emptyText: "Quality classification has not been executed yet.",
      limit: 5,
    },
  );
}

function renderAnomalies(anomalies) {
  renderExpandableCards(
    anomalyList,
    anomalies,
    (item) => `
      <strong>${escapeHtml(formatLabel(item.label))}</strong>
      <span>Source: ${escapeHtml(formatSource(item.source))} | passage ${escapeHtml(item.chunk_id ?? "-")}</span>
      <span>Severity ${escapeHtml(formatMetric(item.anomaly_score))} | decision ${escapeHtml(formatMetric(item.decision_score))}</span>
      <p>${escapeHtml(item.text_preview || "")}</p>
    `,
    {
      emptyTitle: "No anomalies",
      emptyText: "No anomalous item was returned by the current overview.",
      limit: 5,
    },
  );
}

function renderOverviewSearch(results) {
  renderExpandableCards(
    overviewSearchList,
    results,
    (item) => `
      <strong>${escapeHtml(formatSource(item.source))}</strong>
      <span>Passage ${escapeHtml(item.chunk_id ?? "-")} | similarity ${escapeHtml(formatMetric(item.score))}</span>
      <p>${escapeHtml(item.text || "")}</p>
    `,
    {
      emptyTitle: "No associated search",
      emptyText: "The current overview did not store retrieval results.",
      limit: 5,
    },
  );
}

function resetPage() {
  summaryTarget.innerHTML = "";
  summaryTarget.appendChild(
    createEmptyCard(
      "Waiting for analysis",
      "Run the analytical overview to populate the indicators on this page.",
    ),
  );

  clusterPlot.innerHTML = "";
  clusterLegend.innerHTML = "";
  clusterDetail.textContent = "Click a point on the map to inspect the corresponding passage.";
  toggleOverlay(clusterEmpty, true);
  toggleOverlay(metricEmpty, true);
  toggleOverlay(distributionEmpty, true);
  metricChart.innerHTML = "";
  distributionChart.innerHTML = "";
  confusionMatrix.innerHTML = "";
  matrixLabels.textContent = "";
  qualityMetrics.innerHTML = "";
  qualityMessage.className = "banner banner-default";
  qualityMessage.textContent = "Evaluation is not available yet.";

  clusterList.innerHTML = "";
  qualityList.innerHTML = "";
  anomalyList.innerHTML = "";
  overviewSearchList.innerHTML = "";

  clusterList.appendChild(
    createEmptyCard("No clusters", "Topics will appear here after the analysis."),
  );
  qualityList.appendChild(
    createEmptyCard("No quality results", "Quality classification results will appear here."),
  );
  anomalyList.appendChild(
    createEmptyCard("No anomalies", "Out-of-pattern items will be listed here."),
  );
  overviewSearchList.appendChild(
    createEmptyCard("No search results", "Passages retrieved by the overview will appear here."),
  );
}

function toggleOverlay(node, visible) {
  node.style.display = visible ? "grid" : "none";
}

function normalizeMinScore(value) {
  const numeric = Number(value);

  if (!Number.isFinite(numeric)) {
    return 0.6;
  }

  return Math.min(1, Math.max(0, numeric));
}

function getErrorMessage(error) {
  return error instanceof Error ? error.message : "Unexpected failure while building the analysis.";
}
