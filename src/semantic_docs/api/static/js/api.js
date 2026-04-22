const JSON_HEADERS = {
  "Content-Type": "application/json",
};

export async function getStatus() {
  return requestJson("/status");
}

export async function getCachedAnalysis(name) {
  return requestJson(`/analysis/cache/${encodeURIComponent(name)}`);
}

export async function indexFile(file) {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch("/index-file", {
    method: "POST",
    body: formData,
  });

  return parseResponse(response);
}

export async function runSearch(query, topK = 8, minScore = 0.6) {
  return requestJson("/search", {
    method: "POST",
    headers: JSON_HEADERS,
    body: JSON.stringify({
      query,
      top_k: topK,
      min_score: minScore,
    }),
  });
}

export async function runOverview(query, topK = 8, minScore = 0.6) {
  return requestJson("/analysis/overview", {
    method: "POST",
    headers: JSON_HEADERS,
    body: JSON.stringify({
      query,
      top_k: topK,
      min_score: minScore,
      contamination: 0.2,
      min_clusters: 2,
      max_clusters: 8,
      top_terms: 5,
    }),
  });
}

export function formatLabel(value) {
  if (!value) {
    return "No Label";
  }

  const mapping = {
    alta_qualidade: "High Quality",
    revisar: "Review",
    normal: "Normal",
    anomaly: "Anomaly",
  };

  if (mapping[String(value)]) {
    return mapping[String(value)];
  }

  return String(value)
    .replaceAll("_", " ")
    .replace(/\b\w/g, (letter) => letter.toUpperCase());
}

export function formatStrategy(value) {
  const mapping = {
    heuristic_only_single_class: "Heuristic Single Class",
    weak_supervision_with_embeddings: "Weak Supervision with Embeddings",
  };

  return mapping[value] || formatLabel(value);
}

export function formatModelName(value) {
  const mapping = {
    "Regressao Logistica": "Logistic Regression",
    "Regressão Logística": "Logistic Regression",
  };

  return mapping[value] || value || "Unknown Model";
}

export function formatEvaluationMessage(value) {
  const mapping = {
    "Metricas calculadas em divisao treino/teste.": "Metrics computed from a train/test split.",
    "Nao havia amostras suficientes para uma avaliacao confiavel.": "There were not enough samples for a reliable evaluation.",
    "Nao houve diversidade de classes suficiente para avaliar o classificador.": "There was not enough class diversity to evaluate the classifier.",
  };

  return mapping[value] || value || "Evaluation not available.";
}

export function formatMetric(value, decimals = 3) {
  const numeric = Number(value);

  if (!Number.isFinite(numeric)) {
    return "-";
  }

  return numeric.toFixed(decimals);
}

export function formatInteger(value) {
  const numeric = Number(value);

  if (!Number.isFinite(numeric)) {
    return "0";
  }

  return new Intl.NumberFormat("pt-BR", {
    maximumFractionDigits: 0,
  }).format(numeric);
}

export function formatSource(source) {
  if (!source) {
    return "Unknown Source";
  }

  const parts = String(source).split(/[\\/]/);
  return parts[parts.length - 1] || String(source);
}

async function requestJson(url, options = {}) {
  const response = await fetch(url, options);
  return parseResponse(response);
}

async function parseResponse(response) {
  const payload = await response.json();

  if (!response.ok) {
    throw new Error(translateApiMessage(payload.detail || "Failed to load data."));
  }

  return payload;
}

function translateApiMessage(message) {
  const mapping = {
    "Analise ainda nao disponivel.": "Analysis not available yet.",
    "Nenhum documento foi indexado ainda.": "No document has been indexed yet.",
    "Envie um arquivo PDF ou TXT.": "Upload a PDF or TXT file.",
    "Nenhum documento PDF ou TXT foi encontrado para indexacao.": "No PDF or TXT document was found for indexing.",
    "Nao foi possivel gerar chunks a partir dos documentos carregados.": "Could not generate chunks from the loaded documents.",
    "Nao ha dados suficientes no pipeline para executar a analise.": "There is not enough data in the pipeline to run the analysis.",
    "Falha ao carregar dados.": "Failed to load data.",
  };

  return mapping[message] || message;
}
