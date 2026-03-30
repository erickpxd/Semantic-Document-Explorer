from pathlib import Path
import sys

from semantic_docs.loaders.document_loader import load_documents
from semantic_docs.processing.text_chunker import chunk_documents


def main() -> None:
    if len(sys.argv) != 2:
        print("Uso: python3 scripts/read_and_chunk_example.py caminho/do/diretorio")
        raise SystemExit(1)

    directory_path = Path(sys.argv[1])
    documents = load_documents(directory_path)
    chunks = chunk_documents(documents, chunk_size=300, overlap=50)

    print(f"Diretorio lido: {directory_path}")
    print(f"Total de documentos encontrados: {len(documents)}")
    print(f"Total de partes geradas: {len(chunks)}")
    print()

    for chunk in chunks[:3]:
        print(f"Origem: {chunk.source}")
        print(f"Chunk ID: {chunk.chunk_id}")
        print(f"Texto: {chunk.text[:200]}")
        print("-" * 40)


if __name__ == "__main__":
    main()

