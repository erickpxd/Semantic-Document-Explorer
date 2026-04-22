import numpy as np

from semantic_docs.models.document import DocumentChunk
from semantic_docs.retrieval.semantic_search import SemanticSearchEngine


class DummyEmbedder:
    def embed_query(self, query: str) -> np.ndarray:
        return np.array([1.0, 0.0], dtype=np.float32)


def test_semantic_search_filters_by_min_score() -> None:
    chunks = [
        DocumentChunk(source="a.txt", chunk_id=0, text="alpha"),
        DocumentChunk(source="b.txt", chunk_id=1, text="beta"),
        DocumentChunk(source="c.txt", chunk_id=2, text="gamma"),
    ]
    embeddings = np.array(
        [
            [1.0, 0.0],
            [0.6, 0.8],
            [0.2, 0.98],
        ],
        dtype=np.float32,
    )

    engine = SemanticSearchEngine(embedder=DummyEmbedder())
    engine.index_chunks(chunks=chunks, embeddings=embeddings)

    results = engine.search(query="qualquer", top_k=5, min_score=0.75)

    assert len(results) == 1
    assert results[0].chunk_id == 0
    assert results[0].score >= 0.75
