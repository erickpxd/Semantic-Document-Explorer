from __future__ import annotations

import numpy as np
from sentence_transformers import SentenceTransformer

from semantic_docs.models.document import Document, DocumentChunk


DEFAULT_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


class SentenceTransformerEmbedder:
    """Gera embeddings com Sentence Transformers."""

    def __init__(
        self,
        model_name: str = DEFAULT_MODEL_NAME,
        normalize_embeddings: bool = True,
        device: str | None = None,
    ) -> None:
        self.model_name = model_name
        self.normalize_embeddings = normalize_embeddings
        self.model = SentenceTransformer(model_name, device=device)

    def embed_texts(
        self,
        texts: list[str],
        batch_size: int = 32,
        show_progress_bar: bool = False,
    ) -> np.ndarray:
        """Converte uma lista de textos em vetores."""
        if not texts:
            return np.empty((0, 0), dtype=np.float32)

        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=show_progress_bar,
            convert_to_numpy=True,
            normalize_embeddings=self.normalize_embeddings,
        )
        return np.asarray(embeddings, dtype=np.float32)

    def embed_documents(
        self,
        documents: list[Document],
        batch_size: int = 32,
        show_progress_bar: bool = False,
    ) -> np.ndarray:
        """Converte documentos completos em vetores."""
        texts = [document.text for document in documents]

        if not texts:
            return np.empty((0, 0), dtype=np.float32)

        encode_document = getattr(self.model, "encode_document", self.model.encode)
        embeddings = encode_document(
            texts,
            batch_size=batch_size,
            show_progress_bar=show_progress_bar,
            convert_to_numpy=True,
            normalize_embeddings=self.normalize_embeddings,
        )
        return np.asarray(embeddings, dtype=np.float32)

    def embed_chunks(
        self,
        chunks: list[DocumentChunk],
        batch_size: int = 32,
        show_progress_bar: bool = False,
    ) -> np.ndarray:
        """Converte chunks de documentos em vetores."""
        texts = [chunk.text for chunk in chunks]

        if not texts:
            return np.empty((0, 0), dtype=np.float32)

        encode_document = getattr(self.model, "encode_document", self.model.encode)
        embeddings = encode_document(
            texts,
            batch_size=batch_size,
            show_progress_bar=show_progress_bar,
            convert_to_numpy=True,
            normalize_embeddings=self.normalize_embeddings,
        )
        return np.asarray(embeddings, dtype=np.float32)

    def embed_query(self, query: str) -> np.ndarray:
        """Converte uma consulta do usuario em vetor."""
        cleaned_query = query.strip()

        if not cleaned_query:
            raise ValueError("A consulta nao pode ser vazia.")

        encode_query = getattr(self.model, "encode_query", self.model.encode)
        embedding = encode_query(
            cleaned_query,
            convert_to_numpy=True,
            normalize_embeddings=self.normalize_embeddings,
        )
        return np.asarray(embedding, dtype=np.float32)

