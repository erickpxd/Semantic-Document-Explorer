from pathlib import Path
import sys

from semantic_docs.embeddings import DEFAULT_MODEL_NAME, SentenceTransformerEmbedder
from semantic_docs.loaders.document_loader import load_documents
from semantic_docs.processing.text_chunker import chunk_documents


def main() -> None:
    if len(sys.argv) != 2:
        print("Uso: python3 scripts/generate_embeddings_example.py caminho/do/diretorio")
        raise SystemExit(1)

    directory_path = Path(sys.argv[1])
    documents = load_documents(directory_path)

    if not documents:
        print("Nenhum documento PDF ou TXT foi encontrado.")
        raise SystemExit(0)

    chunks = chunk_documents(documents, chunk_size=300, overlap=50)
    embedder = SentenceTransformerEmbedder(model_name=DEFAULT_MODEL_NAME)
    embeddings = embedder.embed_chunks(chunks, show_progress_bar=True)

    print(f"Modelo utilizado: {DEFAULT_MODEL_NAME}")
    print(f"Total de documentos: {len(documents)}")
    print(f"Total de chunks: {len(chunks)}")
    print(f"Formato da matriz de embeddings: {embeddings.shape}")
    print()

    first_chunk = chunks[0]
    print(f"Primeiro chunk: {first_chunk.source} | id={first_chunk.chunk_id}")
    print(first_chunk.text[:200])
    print()
    print("Primeiros 5 valores do embedding:")
    print(embeddings[0][:5])


if __name__ == "__main__":
    main()

