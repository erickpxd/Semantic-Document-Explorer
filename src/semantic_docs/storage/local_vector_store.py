from __future__ import annotations

import json
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np

from semantic_docs.models.document import Document, DocumentChunk


class LocalVectorStore:
    """Persistencia local simples para embeddings e metadados do corpus."""

    def __init__(self, base_directory: str | Path = "data/processed/vector_store") -> None:
        self.base_directory = Path(base_directory)
        self.documents_path = self.base_directory / "documents.json"
        self.chunks_path = self.base_directory / "chunks.json"
        self.document_embeddings_path = self.base_directory / "document_embeddings.npy"
        self.chunk_embeddings_path = self.base_directory / "chunk_embeddings.npy"
        self.manifest_path = self.base_directory / "manifest.json"
        self.analysis_path = self.base_directory / "analysis.json"

    def save_index(
        self,
        *,
        documents: list[Document],
        chunks: list[DocumentChunk],
        document_embeddings: np.ndarray,
        chunk_embeddings: np.ndarray,
        metadata: dict[str, Any],
    ) -> dict[str, Any]:
        self.base_directory.mkdir(parents=True, exist_ok=True)
        self._write_json(self.documents_path, [asdict(document) for document in documents])
        self._write_json(self.chunks_path, [asdict(chunk) for chunk in chunks])
        np.save(self.document_embeddings_path, np.asarray(document_embeddings, dtype=np.float32))
        np.save(self.chunk_embeddings_path, np.asarray(chunk_embeddings, dtype=np.float32))

        manifest = {
            "saved_at": datetime.now(timezone.utc).isoformat(),
            "base_directory": str(self.base_directory),
            "documents_count": len(documents),
            "chunks_count": len(chunks),
            "document_embedding_dimension": self._embedding_dimension(document_embeddings),
            "chunk_embedding_dimension": self._embedding_dimension(chunk_embeddings),
            **metadata,
        }
        self._write_json(self.manifest_path, manifest)
        return manifest

    def load_index(self) -> dict[str, Any] | None:
        required_paths = [
            self.documents_path,
            self.chunks_path,
            self.document_embeddings_path,
            self.chunk_embeddings_path,
            self.manifest_path,
        ]

        if not all(path.exists() for path in required_paths):
            return None

        documents = [Document(**item) for item in self._read_json(self.documents_path)]
        chunks = [DocumentChunk(**item) for item in self._read_json(self.chunks_path)]
        manifest = self._read_json(self.manifest_path)

        return {
            "documents": documents,
            "chunks": chunks,
            "document_embeddings": np.load(self.document_embeddings_path, allow_pickle=False),
            "chunk_embeddings": np.load(self.chunk_embeddings_path, allow_pickle=False),
            "manifest": manifest,
            "analysis": self.load_analysis(),
        }

    def save_analysis(self, name: str, payload: dict[str, Any]) -> dict[str, Any]:
        self.base_directory.mkdir(parents=True, exist_ok=True)
        analysis = self.load_analysis()
        analysis[name] = payload
        self._write_json(self.analysis_path, analysis)
        return analysis

    def load_analysis(self) -> dict[str, Any]:
        if not self.analysis_path.exists():
            return {}

        return self._read_json(self.analysis_path)

    def clear_analysis(self) -> None:
        if self.analysis_path.exists():
            self.analysis_path.unlink()

    def exists(self) -> bool:
        return self.manifest_path.exists()

    def _read_json(self, path: Path) -> Any:
        return json.loads(path.read_text(encoding="utf-8"))

    def _write_json(self, path: Path, payload: Any) -> None:
        path.write_text(
            json.dumps(
                payload,
                ensure_ascii=True,
                indent=2,
                default=self._json_default,
            ),
            encoding="utf-8",
        )

    def _json_default(self, value: Any) -> Any:
        if isinstance(value, (np.integer,)):
            return int(value)

        if isinstance(value, (np.floating,)):
            return float(value)

        if isinstance(value, np.ndarray):
            return value.tolist()

        raise TypeError(f"Tipo nao serializavel: {type(value)!r}")

    def _embedding_dimension(self, embeddings: np.ndarray) -> int:
        embeddings_array = np.asarray(embeddings)

        if embeddings_array.ndim < 2 or embeddings_array.size == 0:
            return 0

        return int(embeddings_array.shape[1])
