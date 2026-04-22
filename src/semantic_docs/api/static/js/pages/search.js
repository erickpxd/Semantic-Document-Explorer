import {
  formatMetric,
  formatSource,
  runSearch,
} from "/dashboard-assets/js/api.js";
import {
  bootstrapPage,
  escapeHtml,
  renderExpandableCards,
  setButtonLoading,
  setPageLoading,
  setPageMessage,
} from "/dashboard-assets/js/shared.js";

const queryInput = document.getElementById("search-query");
const minScoreInput = document.getElementById("search-min-score");
const searchButton = document.getElementById("search-button");
const resultsTarget = document.getElementById("search-results");

document.addEventListener("DOMContentLoaded", () => {
  void initializePage();
});

async function initializePage() {
  setPageLoading(
    true,
    "Loading search",
    "Please wait while the corpus state is checked.",
  );

  try {
    await bootstrapPage("search");
    renderEmptyResults();
  } catch (error) {
    setPageMessage(getErrorMessage(error), "error");
  } finally {
    setPageLoading(false);
  }

  searchButton.addEventListener("click", () => {
    void handleSearch();
  });
  queryInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter") {
      event.preventDefault();
      void handleSearch();
    }
  });
}

async function handleSearch() {
  const query = queryInput.value.trim();
  const minScore = normalizeMinScore(minScoreInput.value);

  if (!query) {
    setPageMessage("Enter a query before running search.", "warning");
    renderEmptyResults();
    return;
  }

  setButtonLoading(searchButton, true, "Searching...");
  setPageLoading(
    true,
    "Running search",
    "The query is being compared against the embeddings stored in the index.",
  );

  try {
    const payload = await runSearch(query, 8, minScore);
    renderResults(payload.results || []);
    setPageMessage(
      `Search completed for <strong>${escapeHtml(payload.query)}</strong>. ${payload.results.length} passages returned with a minimum similarity of <strong>${escapeHtml(minScore.toFixed(2))}</strong>.`,
      "success",
    );
  } catch (error) {
    renderEmptyResults();
    setPageMessage(getErrorMessage(error), "error");
  } finally {
    setButtonLoading(searchButton, false, "Search corpus");
    setPageLoading(false);
  }
}

function renderResults(results) {
  renderExpandableCards(
    resultsTarget,
    results,
    (item) => `
      <strong>${escapeHtml(formatSource(item.source))}</strong>
      <span>Passage ${escapeHtml(item.chunk_id ?? "-")} | similarity ${escapeHtml(formatMetric(item.score))}</span>
      <p>${escapeHtml(item.text)}</p>
    `,
    {
      emptyTitle: "No passages found",
      emptyText: "The query returned no relevant results in the current corpus.",
      limit: 5,
    },
  );
}

function renderEmptyResults() {
  renderExpandableCards(resultsTarget, [], () => "", {
    emptyTitle: "Waiting for query",
    emptyText: "Run a search to display the retrieved passages.",
  });
}

function normalizeMinScore(value) {
  const numeric = Number(value);

  if (!Number.isFinite(numeric)) {
    return 0.6;
  }

  return Math.min(1, Math.max(0, numeric));
}

function getErrorMessage(error) {
  return error instanceof Error ? error.message : "Unexpected failure while running search.";
}
