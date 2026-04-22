import numpy as np

from semantic_docs.models.document import Document, DocumentChunk
from semantic_docs.storage import LocalVectorStore


def test_local_vector_store_persists_index_and_analysis(tmp_path) -> None:
    store = LocalVectorStore(base_directory=tmp_path / "vector_store")
    documents = [Document(source="doc.txt", text="semantic search with embeddings")]
    chunks = [DocumentChunk(source="doc.txt", chunk_id=0, text="semantic search with embeddings")]
    document_embeddings = np.array([[0.1, 0.2, 0.3]], dtype=np.float32)
    chunk_embeddings = np.array([[0.4, 0.5, 0.6]], dtype=np.float32)

    manifest = store.save_index(
        documents=documents,
        chunks=chunks,
        document_embeddings=document_embeddings,
        chunk_embeddings=chunk_embeddings,
        metadata={"model_name": "test-model", "source_directory": "data/raw"},
    )
    store.save_analysis("quality", {"label_distribution": {"alta_qualidade": 1}})
    payload = store.load_index()

    assert manifest["documents_count"] == 1
    assert payload is not None
    assert payload["manifest"]["model_name"] == "test-model"
    assert payload["documents"][0].source == "doc.txt"
    assert payload["chunks"][0].chunk_id == 0
    assert payload["document_embeddings"].shape == (1, 3)
    assert payload["chunk_embeddings"].shape == (1, 3)
    assert payload["analysis"]["quality"]["label_distribution"]["alta_qualidade"] == 1

