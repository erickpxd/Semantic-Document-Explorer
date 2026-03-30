from pathlib import Path
import sys

from semantic_docs.embeddings import DEFAULT_MODEL_NAME, SentenceTransformerEmbedder
from semantic_docs.loaders.document_loader import load_documents
from semantic_docs.processing.text_chunker import chunk_documents
from semantic_docs.retrieval import SemanticSearchEngine


def main() -> None:
    if len(sys.argv) < 3:
        print("Uso: python3 scripts/semantic_search_example.py caminho/do/diretorio 'sua consulta'")
        raise SystemExit(1)

    directory_path = Path(sys.argv[1])
    query = " ".join(sys.argv[2:]).strip()

    documents = load_documents(directory_path)

    if not documents:
        print("Nenhum documento PDF ou TXT foi encontrado.")
        raise SystemExit(0)

    chunks = chunk_documents(documents, chunk_size=300, overlap=50)
    embedder = SentenceTransformerEmbedder(model_name=DEFAULT_MODEL_NAME)
    chunk_embeddings = embedder.embed_chunks(chunks, show_progress_bar=True)

    search_engine = SemanticSearchEngine(embedder=embedder)
    search_engine.index_chunks(chunks=chunks, embeddings=chunk_embeddings)
    results = search_engine.search(query=query, top_k=3)

    print(f"Consulta: {query}")
    print(f"Modelo utilizado: {DEFAULT_MODEL_NAME}")
    print(f"Total de documentos: {len(documents)}")
    print(f"Total de chunks: {len(chunks)}")
    print()
    print("Resultados mais relevantes:")

    for result in results:
        print(f"Arquivo: {result.source}")
        print(f"Chunk ID: {result.chunk_id}")
        print(f"Score de similaridade: {result.score:.4f}")
        print(f"Trecho: {result.text[:220]}")
        print("-" * 50)


if __name__ == "__main__":
    main()

