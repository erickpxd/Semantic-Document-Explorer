from __future__ import annotations

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from semantic_docs.embeddings import SentenceTransformerEmbedder
from semantic_docs.models.document import DocumentChunk, SearchResult


class SemanticSearchEngine:
    """Executa busca semantica usando embeddings e similaridade de cosseno."""

    def __init__(self, embedder: SentenceTransformerEmbedder) -> None:
        self.embedder = embedder
        self.chunks: list[DocumentChunk] = []
        self.chunk_embeddings = np.empty((0, 0), dtype=np.float32)

    def index_chunks(
        self,
        chunks: list[DocumentChunk],
        embeddings: np.ndarray | None = None,
    ) -> None:
        """Armazena os chunks e seus embeddings para busca posterior."""
        self.chunks = chunks

        if not chunks:
            self.chunk_embeddings = np.empty((0, 0), dtype=np.float32)
            return

        if embeddings is None:
            embeddings = self.embedder.embed_chunks(chunks)

        if len(embeddings) != len(chunks):
            raise ValueError("A quantidade de embeddings deve ser igual a quantidade de chunks.")

        self.chunk_embeddings = np.asarray(embeddings, dtype=np.float32)

    def search(
        self,
        query: str,
        top_k: int = 5,
        min_score: float = 0.0,
    ) -> list[SearchResult]:
        """Retorna os chunks mais relevantes para a consulta."""
        if not self.chunks or self.chunk_embeddings.size == 0:
            raise ValueError("Nenhum chunk foi indexado para busca.")

        if top_k <= 0:
            raise ValueError("top_k deve ser maior que zero.")

        if not 0.0 <= min_score <= 1.0:
            raise ValueError("min_score deve estar entre 0.0 e 1.0.")

        query_embedding = self.embedder.embed_query(query).reshape(1, -1)
        scores = cosine_similarity(query_embedding, self.chunk_embeddings)[0]

        ranked_indices = np.argsort(scores)[::-1]

        results: list[SearchResult] = []

        for index in ranked_indices:
            score = float(scores[index])

            if score < min_score:
                continue

            chunk = self.chunks[index]
            results.append(
                SearchResult(
                    source=chunk.source,
                    chunk_id=chunk.chunk_id,
                    text=chunk.text,
                    score=score,
                )
            )

            if len(results) >= top_k:
                break

        return results
