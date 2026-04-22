import {
  formatInteger,
  formatMetric,
  formatSource,
  getCachedAnalysis,
} from "/dashboard-assets/js/api.js";
import {
  bootstrapPage,
  createEmptyCard,
  renderInfoCards,
  setPageLoading,
  setPageMessage,
} from "/dashboard-assets/js/shared.js";

const statusCardsTarget = document.getElementById("overview-status-cards");
const analysisCardsTarget = document.getElementById("overview-analysis-cards");

document.addEventListener("DOMContentLoaded", () => {
  void initializePage();
});

async function initializePage() {
  setPageLoading(
    true,
    "Loading overview",
    "Please wait while the current system state and saved summaries are loaded.",
  );

  try {
    const status = await bootstrapPage("overview");
    renderStatusCards(status);

    const hasOverview = await renderOverviewCards();
    updateMessage(status, hasOverview);
  } catch (error) {
    renderEmptyState();
    setPageMessage(getErrorMessage(error), "error");
  } finally {
    setPageLoading(false);
  }
}

function renderStatusCards(status) {
  const analysisCount = status.available_analyses?.length || 0;
  const sources = (status.document_sources || []).slice(0, 2).map(formatSource);

  renderInfoCards(statusCardsTarget, [
    {
      label: "Status",
      value: status.indexed ? "Indexed" : "Not Indexed",
      helper: status.indexed
        ? "Corpus is available for search and analysis."
        : "Upload a PDF or TXT file from the indexing page.",
    },
    {
      label: "Files",
      value: formatInteger(status.documents_loaded),
      helper: sources.length > 0 ? sources.join(" | ") : "No source loaded.",
    },
    {
      label: "Chunks",
      value: formatInteger(status.chunks_loaded),
      helper: `Active model: ${status.model_name}`,
    },
    {
      label: "Saved analyses",
      value: formatInteger(analysisCount),
      helper: status.persisted_index_available
        ? "Vector index persisted to disk."
        : "Index has not been persisted yet.",
    },
  ]);
}

async function renderOverviewCards() {
  analysisCardsTarget.innerHTML = "";

  try {
    const overview = await getCachedAnalysis("overview");
    const qualityItems = overview.quality?.items?.length || 0;
    const clusterCount = overview.clusters?.cluster_count || 0;
    const anomalies = overview.anomalies?.length || 0;
    const retrievalCount = overview.search?.length || 0;
    const silhouette = overview.clusters?.silhouette_score;

    renderInfoCards(analysisCardsTarget, [
      {
        label: "Topics",
        value: formatInteger(clusterCount),
        helper:
          silhouette === null || silhouette === undefined
            ? "Silhouette is unavailable for the current set."
            : `Silhouette ${formatMetric(silhouette)}`,
      },
      {
        label: "Evaluated items",
        value: formatInteger(qualityItems),
        helper: `Classifier: ${overview.quality?.model_name || "Logistic Regression"}`,
      },
      {
        label: "Anomalies",
        value: formatInteger(anomalies),
        helper: "Most recent out-of-pattern items.",
      },
      {
        label: "Retrieved passages",
        value: formatInteger(retrievalCount),
        helper: `Saved query: ${buildSearchHelper(overview.search)}`,
      },
    ]);

    return true;
  } catch (error) {
    analysisCardsTarget.appendChild(
      createEmptyCard(
        "No recorded analysis",
        "The analysis page consolidates clusters, quality, anomalies, and search. Run it after indexing.",
      ),
    );
    return false;
  }
}

function updateMessage(status, hasOverview) {
  if (!status.indexed) {
    setPageMessage(
      "No file has been indexed yet. The correct next step is to open the <strong>Indexing</strong> page and upload a PDF or TXT file.",
      "warning",
    );
    return;
  }

  if (!hasOverview) {
    setPageMessage(
      "The corpus is ready, but you still need to run the <strong>Full Analysis</strong> to populate the cluster, quality, and anomaly panels.",
      "default",
    );
    return;
  }

  setPageMessage(
    "System loaded successfully. This overview now works as the starting page of the flow: status, sources, and latest saved overview.",
    "success",
  );
}

function renderEmptyState() {
  statusCardsTarget.innerHTML = "";
  analysisCardsTarget.innerHTML = "";
  statusCardsTarget.appendChild(
    createEmptyCard("Failed to load", "The system state could not be retrieved."),
  );
  analysisCardsTarget.appendChild(
    createEmptyCard("No summary", "The analysis overview cannot be displayed right now."),
  );
}

function buildSearchHelper(results) {
  if (!results || results.length === 0) {
    return "no saved passage";
  }

  return formatSource(results[0].source);
}

function getErrorMessage(error) {
  return error instanceof Error ? error.message : "Unexpected failure while loading the page.";
}
