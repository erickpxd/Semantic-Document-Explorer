from __future__ import annotations

from pathlib import Path

from semantic_docs.embeddings import DEFAULT_MODEL_NAME, SentenceTransformerEmbedder
from semantic_docs.loaders.document_loader import load_documents
from semantic_docs.ml import DocumentAnomalyDetector
from semantic_docs.models.document import AnomalyResult, Document, DocumentChunk, SearchResult
from semantic_docs.processing.text_chunker import chunk_documents
from semantic_docs.retrieval import SemanticSearchEngine


class DocumentPipelineService:
    """Executa ingestao, embeddings, busca e deteccao de anomalias."""

    def __init__(
        self,
        data_directory: str | Path = "data/raw",
        model_name: str = DEFAULT_MODEL_NAME,
        chunk_size: int = 300,
        overlap: int = 50,
    ) -> None:
        self.data_directory = Path(data_directory)
        self.model_name = model_name
        self.chunk_size = chunk_size
        self.overlap = overlap

        self.embedder: SentenceTransformerEmbedder | None = None
        self.search_engine: SemanticSearchEngine | None = None

        self.documents: list[Document] = []
        self.chunks: list[DocumentChunk] = []
        self.document_embeddings = None
        self.chunk_embeddings = None
        self.is_indexed = False

    def index_documents(self, data_directory: str | Path | None = None) -> dict[str, int | str]:
        """Carrega, processa e indexa os documentos do diretorio informado."""
        self._ensure_runtime()
        directory = Path(data_directory) if data_directory is not None else self.data_directory
        documents = load_documents(directory)

        if not documents:
            raise ValueError("Nenhum documento PDF ou TXT foi encontrado para indexacao.")

        chunks = chunk_documents(
            documents,
            chunk_size=self.chunk_size,
            overlap=self.overlap,
        )

        if not chunks:
            raise ValueError("Nao foi possivel gerar chunks a partir dos documentos carregados.")

        document_embeddings = self.embedder.embed_documents(documents)
        chunk_embeddings = self.embedder.embed_chunks(chunks)

        self.data_directory = directory
        self.documents = documents
        self.chunks = chunks
        self.document_embeddings = document_embeddings
        self.chunk_embeddings = chunk_embeddings
        self.search_engine.index_chunks(chunks=chunks, embeddings=chunk_embeddings)
        self.is_indexed = True

        return {
            "directory": str(directory),
            "documents_indexed": len(documents),
            "chunks_indexed": len(chunks),
            "embedding_dimension": int(chunk_embeddings.shape[1]),
        }

    def search(self, query: str, top_k: int = 5) -> list[SearchResult]:
        self._ensure_indexed()
        self._ensure_runtime()
        return self.search_engine.search(query=query, top_k=top_k)

    def detect_anomalies(self, contamination: float = 0.2) -> list[dict[str, int | str | float]]:
        self._ensure_indexed()

        if len(self.documents) >= 2:
            items = self.documents
            embeddings = self.document_embeddings
            item_kind = "document"
        else:
            items = self.chunks
            embeddings = self.chunk_embeddings
            item_kind = "chunk"

        detector = DocumentAnomalyDetector(contamination=contamination)
        detector.fit(embeddings)
        results = detector.detect(embeddings)

        return [
            {
                "item_id": result.item_id,
                "item_kind": item_kind,
                "source": items[result.item_id].source,
                "chunk_id": getattr(items[result.item_id], "chunk_id", None),
                "label": result.label,
                "decision_score": result.decision_score,
                "anomaly_score": result.anomaly_score,
                "text_preview": items[result.item_id].text[:250],
            }
            for result in sorted(results, key=lambda item: item.anomaly_score, reverse=True)
        ]

    def get_status(self) -> dict[str, int | str | bool]:
        return {
            "indexed": self.is_indexed,
            "data_directory": str(self.data_directory),
            "documents_loaded": len(self.documents),
            "chunks_loaded": len(self.chunks),
            "model_name": self.model_name,
        }

    def _ensure_indexed(self) -> None:
        if not self.is_indexed:
            raise ValueError("Nenhum documento foi indexado ainda.")

    def _ensure_runtime(self) -> None:
        if self.embedder is None:
            self.embedder = SentenceTransformerEmbedder(model_name=self.model_name)

        if self.search_engine is None:
            self.search_engine = SemanticSearchEngine(embedder=self.embedder)
