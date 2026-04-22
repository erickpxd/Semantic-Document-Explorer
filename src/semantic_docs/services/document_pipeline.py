from __future__ import annotations

from pathlib import Path

from semantic_docs.analysis import DocumentClusterAnalyzer, DomainQualityAnalyzer
from semantic_docs.embeddings import DEFAULT_MODEL_NAME, SentenceTransformerEmbedder
from semantic_docs.loaders.document_loader import load_documents
from semantic_docs.ml import DocumentAnomalyDetector
from semantic_docs.models.document import Document, DocumentChunk, SearchResult
from semantic_docs.processing.text_chunker import chunk_documents
from semantic_docs.retrieval import SemanticSearchEngine
from semantic_docs.storage import LocalVectorStore


class DocumentPipelineService:
    """Executa ingestao, embeddings, busca e deteccao de anomalias."""

    def __init__(
        self,
        data_directory: str | Path = "data/raw",
        model_name: str = DEFAULT_MODEL_NAME,
        chunk_size: int = 300,
        overlap: int = 50,
        processed_directory: str | Path = "data/processed/vector_store",
    ) -> None:
        self.data_directory = Path(data_directory)
        self.model_name = model_name
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.vector_store = LocalVectorStore(base_directory=processed_directory)

        self.embedder: SentenceTransformerEmbedder | None = None
        self.search_engine: SemanticSearchEngine | None = None

        self.documents: list[Document] = []
        self.chunks: list[DocumentChunk] = []
        self.document_embeddings = None
        self.chunk_embeddings = None
        self.is_indexed = False
        self.analysis_cache: dict[str, object] = {}

        self._restore_index_from_disk()

    def index_documents(self, data_directory: str | Path | None = None) -> dict[str, object]:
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
        self.analysis_cache = {}
        self.vector_store.clear_analysis()
        self._persist_index(source_directory=str(directory))

        return {
            "directory": str(directory),
            "documents_indexed": len(documents),
            "chunks_indexed": len(chunks),
            "embedding_dimension": int(chunk_embeddings.shape[1]),
            "vector_store_path": str(self.vector_store.base_directory),
        }

    def replace_source(self, current_source: str, new_source: str) -> None:
        for document in self.documents:
            if document.source == current_source:
                document.source = new_source

        for chunk in self.chunks:
            if chunk.source == current_source:
                chunk.source = new_source

        if self.search_engine is not None:
            self.search_engine.index_chunks(
                chunks=self.chunks,
                embeddings=self.chunk_embeddings,
            )

        self._persist_index(source_directory=str(self.data_directory))

    def search(
        self,
        query: str,
        top_k: int = 5,
        min_score: float = 0.0,
    ) -> list[SearchResult]:
        self._ensure_indexed()
        self._ensure_runtime()
        return self.search_engine.search(query=query, top_k=top_k, min_score=min_score)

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

        payload = [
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
        self.analysis_cache["anomalies"] = {
            "contamination": contamination,
            "results": payload,
        }
        self.vector_store.save_analysis("anomalies", self.analysis_cache["anomalies"])
        return payload

    def analyze_clusters(
        self,
        min_clusters: int = 2,
        max_clusters: int = 8,
        top_terms: int = 5,
        prefer_chunks: bool = True,
    ) -> dict[str, object]:
        self._ensure_indexed()
        items, embeddings, item_kind = self._select_analysis_items(
            prefer_chunks=prefer_chunks,
            minimum_items=3,
        )
        analyzer = DocumentClusterAnalyzer()
        payload = analyzer.analyze(
            items=items,
            embeddings=embeddings,
            min_clusters=min_clusters,
            max_clusters=max_clusters,
            top_terms=top_terms,
        )
        payload["item_kind"] = item_kind
        self.analysis_cache["clusters"] = payload
        self.vector_store.save_analysis("clusters", payload)
        return payload

    def assess_quality(self, prefer_chunks: bool = True) -> dict[str, object]:
        self._ensure_indexed()
        items, embeddings, item_kind = self._select_analysis_items(
            prefer_chunks=prefer_chunks,
            minimum_items=1,
        )
        analyzer = DomainQualityAnalyzer()
        payload = analyzer.analyze(items=items, embeddings=embeddings)
        payload["item_kind"] = item_kind
        self.analysis_cache["quality"] = payload
        self.vector_store.save_analysis("quality", payload)
        return payload

    def run_full_analysis(
        self,
        query: str | None = None,
        top_k: int = 5,
        min_score: float = 0.0,
        contamination: float = 0.2,
        min_clusters: int = 2,
        max_clusters: int = 8,
        top_terms: int = 5,
    ) -> dict[str, object]:
        self._ensure_indexed()
        quality = self.assess_quality()
        clusters = self.analyze_clusters(
            min_clusters=min_clusters,
            max_clusters=max_clusters,
            top_terms=top_terms,
        )
        anomalies = self.detect_anomalies(contamination=contamination)
        search_results = (
            self.search(query=query, top_k=top_k, min_score=min_score)
            if query
            else []
        )

        payload = {
            "query": query,
            "search_top_k": top_k,
            "search_min_score": min_score,
            "quality": quality,
            "clusters": clusters,
            "anomalies": anomalies,
            "search": [
                {
                    "source": result.source,
                    "chunk_id": result.chunk_id,
                    "score": result.score,
                    "text": result.text,
                }
                for result in search_results
            ],
        }
        self.analysis_cache["overview"] = payload
        payload["status"] = self.get_status()
        self.vector_store.save_analysis("overview", payload)
        return payload

    def get_status(self) -> dict[str, object]:
        return {
            "indexed": self.is_indexed,
            "data_directory": str(self.data_directory),
            "documents_loaded": len(self.documents),
            "chunks_loaded": len(self.chunks),
            "document_sources": [document.source for document in self.documents[:5]],
            "model_name": self.model_name,
            "vector_store_path": str(self.vector_store.base_directory),
            "persisted_index_available": self.vector_store.exists(),
            "available_analyses": sorted(self.analysis_cache.keys()),
        }

    def get_cached_analysis(self, name: str) -> dict[str, object] | None:
        payload = self.analysis_cache.get(name)

        if payload is None:
            return None

        return dict(payload)

    def _ensure_indexed(self) -> None:
        if not self.is_indexed:
            raise ValueError("Nenhum documento foi indexado ainda.")

    def _ensure_runtime(self) -> None:
        if self.embedder is None:
            self.embedder = SentenceTransformerEmbedder(model_name=self.model_name)

        if self.search_engine is None:
            self.search_engine = SemanticSearchEngine(embedder=self.embedder)
            if self.chunks and self.chunk_embeddings is not None:
                self.search_engine.index_chunks(
                    chunks=self.chunks,
                    embeddings=self.chunk_embeddings,
                )

    def _select_analysis_items(
        self,
        *,
        prefer_chunks: bool,
        minimum_items: int,
    ) -> tuple[list[Document | DocumentChunk], object, str]:
        if prefer_chunks and len(self.chunks) >= minimum_items and self.chunk_embeddings is not None:
            return self.chunks, self.chunk_embeddings, "chunk"

        if len(self.documents) >= minimum_items and self.document_embeddings is not None:
            return self.documents, self.document_embeddings, "document"

        if self.chunks and self.chunk_embeddings is not None:
            return self.chunks, self.chunk_embeddings, "chunk"

        if self.documents and self.document_embeddings is not None:
            return self.documents, self.document_embeddings, "document"

        raise ValueError("Nao ha dados suficientes no pipeline para executar a analise.")

    def _restore_index_from_disk(self) -> None:
        payload = self.vector_store.load_index()

        if payload is None:
            return

        manifest = payload["manifest"]
        self.documents = payload["documents"]
        self.chunks = payload["chunks"]
        self.document_embeddings = payload["document_embeddings"]
        self.chunk_embeddings = payload["chunk_embeddings"]
        self.analysis_cache = payload.get("analysis", {})
        self.data_directory = Path(str(manifest.get("source_directory", self.data_directory)))
        self.model_name = str(manifest.get("model_name", self.model_name))
        self.chunk_size = int(manifest.get("chunk_size", self.chunk_size))
        self.overlap = int(manifest.get("overlap", self.overlap))
        self.is_indexed = bool(self.documents and self.chunks)

    def _persist_index(self, source_directory: str) -> None:
        self.vector_store.save_index(
            documents=self.documents,
            chunks=self.chunks,
            document_embeddings=self.document_embeddings,
            chunk_embeddings=self.chunk_embeddings,
            metadata={
                "source_directory": source_directory,
                "model_name": self.model_name,
                "chunk_size": self.chunk_size,
                "overlap": self.overlap,
            },
        )
