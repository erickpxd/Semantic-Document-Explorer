from semantic_docs.models.document import Document, DocumentChunk


def normalize_text(text: str) -> str:
    """Remove espacos extras e linhas vazias desnecessarias."""
    lines = [line.strip() for line in text.splitlines()]
    non_empty_lines = [line for line in lines if line]
    return "\n".join(non_empty_lines)


def split_text_into_chunks(
    text: str,
    chunk_size: int = 500,
    overlap: int = 100,
) -> list[str]:
    """Divide um texto em blocos menores com sobreposicao."""
    if chunk_size <= 0:
        raise ValueError("chunk_size deve ser maior que zero.")

    if overlap < 0:
        raise ValueError("overlap nao pode ser negativo.")

    if overlap >= chunk_size:
        raise ValueError("overlap deve ser menor que chunk_size.")

    normalized_text = normalize_text(text)

    if not normalized_text:
        return []

    chunks: list[str] = []
    start = 0
    text_length = len(normalized_text)

    while start < text_length:
        end = min(start + chunk_size, text_length)
        chunk = normalized_text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end == text_length:
            break

        start = end - overlap

    return chunks


def chunk_document(
    document: Document,
    chunk_size: int = 500,
    overlap: int = 100,
) -> list[DocumentChunk]:
    """Divide um documento em partes menores."""
    chunks = split_text_into_chunks(
        text=document.text,
        chunk_size=chunk_size,
        overlap=overlap,
    )

    return [
        DocumentChunk(source=document.source, chunk_id=index, text=chunk_text)
        for index, chunk_text in enumerate(chunks)
    ]


def chunk_documents(
    documents: list[Document],
    chunk_size: int = 500,
    overlap: int = 100,
) -> list[DocumentChunk]:
    """Divide varios documentos em partes menores."""
    all_chunks: list[DocumentChunk] = []

    for document in documents:
        all_chunks.extend(
            chunk_document(
                document=document,
                chunk_size=chunk_size,
                overlap=overlap,
            )
        )

    return all_chunks

