import { formatInteger, formatSource, indexFile } from "/dashboard-assets/js/api.js";
import {
  bootstrapPage,
  createEmptyCard,
  refreshSidebarStatus,
  renderInfoCards,
  setButtonLoading,
  setPageLoading,
  setPageMessage,
} from "/dashboard-assets/js/shared.js";

const fileInput = document.getElementById("document-file");
const selectedFileNode = document.getElementById("selected-file");
const indexButton = document.getElementById("index-button");
const summaryTarget = document.getElementById("index-summary-cards");

document.addEventListener("DOMContentLoaded", () => {
  void initializePage();
});

async function initializePage() {
  renderEmptySummary();
  fileInput.addEventListener("change", handleFileSelection);
  indexButton.addEventListener("click", () => {
    void handleIndexing();
  });

  setPageLoading(
    true,
    "Loading indexing",
    "Please wait while the system state is validated before upload.",
  );

  try {
    const status = await bootstrapPage("indexing");

    if (status.indexed && status.document_sources?.length) {
      setPageMessage(
        `A corpus is currently loaded. Latest visible source: <strong>${formatSource(status.document_sources[0])}</strong>.`,
        "default",
      );
    }
  } catch (error) {
    setPageMessage(getErrorMessage(error), "error");
  } finally {
    setPageLoading(false);
  }
}

function handleFileSelection() {
  const file = fileInput.files?.[0];
  selectedFileNode.textContent = file
    ? `${file.name} | ${formatInteger(file.size)} bytes`
    : "No file selected.";
}

async function handleIndexing() {
  const file = fileInput.files?.[0];

  if (!file) {
    setPageMessage("Select a PDF or TXT file before indexing.", "warning");
    return;
  }

  setButtonLoading(indexButton, true, "Indexing...");
  setPageLoading(
    true,
    "Indexing file",
    "Text, chunks, embeddings, and the vector index are being processed.",
  );

  try {
    const payload = await indexFile(file);
    renderSummary(payload);
    await refreshSidebarStatus();
    setPageMessage(
      "File indexed successfully. You can now proceed to search or analysis.",
      "success",
    );
  } catch (error) {
    renderEmptySummary();
    setPageMessage(getErrorMessage(error), "error");
  } finally {
    setButtonLoading(indexButton, false, "Index file");
    setPageLoading(false);
  }
}

function renderSummary(payload) {
  renderInfoCards(summaryTarget, [
    {
      label: "File",
      value: payload.original_filename || payload.display_source || "unknown",
      helper: "Latest upload processed by the API.",
    },
    {
      label: "Documents",
      value: formatInteger(payload.documents_indexed),
      helper: `Displayed source: ${formatSource(payload.display_source || payload.original_filename)}`,
    },
    {
      label: "Chunks",
      value: formatInteger(payload.chunks_indexed),
      helper: "Passages generated for search and analysis.",
    },
    {
      label: "Dimension",
      value: formatInteger(payload.embedding_dimension),
      helper: "Vector size returned by the embedding model.",
    },
    {
      label: "Vector index",
      value: "Persisted",
      helper: payload.vector_store_path || "Vector directory unavailable.",
    },
  ]);
}

function renderEmptySummary() {
  summaryTarget.innerHTML = "";
  summaryTarget.appendChild(
    createEmptyCard(
      "No recent indexing",
      "Upload a file to fill in the latest indexing summary.",
    ),
  );
}

function getErrorMessage(error) {
  return error instanceof Error ? error.message : "Unexpected failure during indexing.";
}
