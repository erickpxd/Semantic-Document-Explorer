from __future__ import annotations

from pathlib import Path
import re
from typing import Sequence

import numpy as np
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import silhouette_score
from sklearn.metrics.pairwise import cosine_similarity

from semantic_docs.models.document import Document, DocumentChunk


COMMON_STOPWORDS = {
    "a",
    "after",
    "about",
    "agora",
    "an",
    "and",
    "ao",
    "aos",
    "are",
    "as",
    "at",
    "ate",
    "before",
    "because",
    "but",
    "by",
    "cada",
    "com",
    "como",
    "contra",
    "da",
    "das",
    "de",
    "del",
    "dela",
    "dele",
    "deles",
    "depois",
    "desse",
    "desta",
    "do",
    "dos",
    "during",
    "com",
    "e",
    "em",
    "enquanto",
    "entao",
    "entre",
    "essa",
    "esse",
    "esta",
    "este",
    "etc",
    "ha",
    "há",
    "for",
    "from",
    "if",
    "for",
    "in",
    "into",
    "is",
    "isso",
    "isto",
    "la",
    "mais",
    "mas",
    "menos",
    "na",
    "nas",
    "nao",
    "nem",
    "não",
    "no",
    "nos",
    "num",
    "numa",
    "o",
    "of",
    "on",
    "or",
    "os",
    "ou",
    "para",
    "pela",
    "pelas",
    "pelo",
    "pelos",
    "por",
    "porque",
    "quando",
    "que",
    "quem",
    "se",
    "sem",
    "so",
    "sobre",
    "sua",
    "suas",
    "seu",
    "seus",
    "than",
    "that",
    "the",
    "then",
    "there",
    "these",
    "this",
    "to",
    "um",
    "uma",
    "under",
    "using",
    "with",
    "without",
    "y",
    "é",
    "na",
}


class DocumentClusterAnalyzer:
    """Executa clusterizacao e projecao 2D para exploracao do corpus."""

    def __init__(self, random_state: int = 42) -> None:
        self.random_state = random_state

    def analyze(
        self,
        items: Sequence[Document | DocumentChunk],
        embeddings: np.ndarray,
        min_clusters: int = 2,
        max_clusters: int = 8,
        top_terms: int = 5,
    ) -> dict[str, object]:
        if not items:
            raise ValueError("Nenhum item foi fornecido para clusterizacao.")

        if len(items) != len(embeddings):
            raise ValueError("A quantidade de itens deve ser igual a quantidade de embeddings.")

        embeddings_array = np.asarray(embeddings, dtype=np.float32)
        cluster_labels, cluster_count, silhouette = self._cluster_embeddings(
            embeddings=embeddings_array,
            min_clusters=min_clusters,
            max_clusters=max_clusters,
        )
        coordinates = self._project_embeddings(embeddings_array)
        cluster_summaries = self._build_cluster_summaries(
            items=items,
            embeddings=embeddings_array,
            cluster_labels=cluster_labels,
            top_terms=top_terms,
        )
        cluster_names = {
            int(summary["cluster_id"]): str(summary["cluster_name"])
            for summary in cluster_summaries
        }
        points = [
            {
                "item_id": index,
                "cluster_id": int(cluster_labels[index]),
                "cluster_name": cluster_names[int(cluster_labels[index])],
                "source": items[index].source,
                "chunk_id": getattr(items[index], "chunk_id", None),
                "x": float(coordinates[index, 0]),
                "y": float(coordinates[index, 1]),
                "text_preview": self._preview_text(items[index].text),
            }
            for index in range(len(items))
        ]

        return {
            "algorithm": "kmeans",
            "projection_method": "pca",
            "cluster_count": cluster_count,
            "silhouette_score": silhouette,
            "clusters": cluster_summaries,
            "points": points,
        }

    def _cluster_embeddings(
        self,
        embeddings: np.ndarray,
        min_clusters: int,
        max_clusters: int,
    ) -> tuple[np.ndarray, int, float | None]:
        sample_count = len(embeddings)

        if sample_count < 3:
            return np.zeros(sample_count, dtype=int), 1, None

        candidate_min = max(2, min_clusters)
        candidate_max = min(max_clusters, sample_count - 1)

        if candidate_min > candidate_max:
            return np.zeros(sample_count, dtype=int), 1, None

        best_labels: np.ndarray | None = None
        best_cluster_count = 1
        best_silhouette: float | None = None

        for cluster_count in range(candidate_min, candidate_max + 1):
            model = KMeans(
                n_clusters=cluster_count,
                n_init=10,
                random_state=self.random_state,
            )
            labels = model.fit_predict(embeddings)

            if len(set(labels.tolist())) < 2:
                continue

            score = float(silhouette_score(embeddings, labels))

            if best_silhouette is None or score > best_silhouette:
                best_labels = labels
                best_cluster_count = cluster_count
                best_silhouette = score

        if best_labels is None:
            return np.zeros(sample_count, dtype=int), 1, None

        return best_labels.astype(int), best_cluster_count, best_silhouette

    def _project_embeddings(self, embeddings: np.ndarray) -> np.ndarray:
        sample_count = len(embeddings)

        if sample_count == 0:
            return np.empty((0, 2), dtype=np.float32)

        if sample_count == 1:
            return np.zeros((1, 2), dtype=np.float32)

        component_count = min(2, embeddings.shape[1], sample_count)
        projection = PCA(n_components=component_count).fit_transform(embeddings)

        if component_count == 1:
            zeros = np.zeros((sample_count, 1), dtype=np.float32)
            projection = np.hstack([projection, zeros])

        return np.asarray(projection[:, :2], dtype=np.float32)

    def _build_cluster_summaries(
        self,
        items: Sequence[Document | DocumentChunk],
        embeddings: np.ndarray,
        cluster_labels: np.ndarray,
        top_terms: int,
    ) -> list[dict[str, object]]:
        texts = [item.text for item in items]
        tfidf_matrix, vocabulary = self._build_tfidf_matrix(texts=texts)
        summaries: list[dict[str, object]] = []

        for cluster_id in sorted(set(cluster_labels.tolist())):
            indices = np.flatnonzero(cluster_labels == cluster_id)
            representative_index = self._find_representative_index(
                embeddings=embeddings,
                indices=indices,
            )
            terms = self._extract_top_terms(
                tfidf_matrix=tfidf_matrix,
                vocabulary=vocabulary,
                indices=indices,
                top_terms=top_terms,
            )
            cluster_name = ", ".join(terms[:3]) if terms else f"tema_{cluster_id + 1}"
            summaries.append(
                {
                    "cluster_id": int(cluster_id),
                    "cluster_name": cluster_name,
                    "item_count": int(len(indices)),
                    "top_terms": terms,
                    "sources": sorted({Path(items[index].source).name for index in indices}),
                    "representative_source": items[representative_index].source,
                    "representative_chunk_id": getattr(
                        items[representative_index],
                        "chunk_id",
                        None,
                    ),
                    "representative_text": self._preview_text(items[representative_index].text),
                }
            )

        return summaries

    def _build_tfidf_matrix(
        self,
        texts: list[str],
    ) -> tuple[np.ndarray | None, list[str]]:
        try:
            vectorizer = TfidfVectorizer(
                stop_words=list(COMMON_STOPWORDS),
                max_features=1000,
                ngram_range=(1, 2),
            )
            matrix = vectorizer.fit_transform(texts)
        except ValueError:
            return None, []

        return matrix, vectorizer.get_feature_names_out().tolist()

    def _extract_top_terms(
        self,
        tfidf_matrix: np.ndarray | None,
        vocabulary: list[str],
        indices: np.ndarray,
        top_terms: int,
    ) -> list[str]:
        if tfidf_matrix is None or not vocabulary:
            return []

        cluster_matrix = tfidf_matrix[indices]
        weights = np.asarray(cluster_matrix.mean(axis=0)).ravel()
        ranked_indices = np.argsort(weights)[::-1]

        terms: list[str] = []

        for term_index in ranked_indices:
            if len(terms) >= top_terms:
                break

            if weights[term_index] <= 0:
                break

            candidate = vocabulary[int(term_index)]

            if not self._is_useful_term(candidate):
                continue

            if candidate in terms:
                continue

            terms.append(candidate)

        return terms

    def _is_useful_term(self, term: str) -> bool:
        tokens = re.findall(r"[a-zA-ZÀ-ÿ0-9_-]+", term.lower())

        if not tokens:
            return False

        if all(token.isdigit() for token in tokens):
            return False

        if len(tokens) > 1 and len(set(tokens)) == 1:
            return False

        meaningful_tokens = [
            token
            for token in tokens
            if len(token) >= 3 and token not in COMMON_STOPWORDS and not token.isdigit()
        ]

        if not meaningful_tokens:
            return False

        if len(tokens) != len(meaningful_tokens):
            return False

        return True

    def _find_representative_index(
        self,
        embeddings: np.ndarray,
        indices: np.ndarray,
    ) -> int:
        if len(indices) == 1:
            return int(indices[0])

        cluster_embeddings = embeddings[indices]
        centroid = cluster_embeddings.mean(axis=0, keepdims=True)
        scores = cosine_similarity(cluster_embeddings, centroid).ravel()
        local_index = int(np.argmax(scores))
        return int(indices[local_index])

    def _preview_text(self, text: str, max_length: int = 180) -> str:
        compact = " ".join(text.split())

        if len(compact) <= max_length:
            return compact

        return compact[: max_length - 3].rstrip() + "..."
