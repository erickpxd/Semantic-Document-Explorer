from pathlib import Path

from semantic_docs.loaders.pdf_loader import extract_text_from_pdf
from semantic_docs.loaders.txt_loader import extract_text_from_txt
from semantic_docs.models.document import Document


SUPPORTED_EXTENSIONS = {".pdf", ".txt"}


def load_documents(directory_path: str | Path) -> list[Document]:
    """Carrega documentos PDF e TXT a partir de um diretorio ou arquivo."""
    path = Path(directory_path)

    if not path.exists():
        raise FileNotFoundError(f"Caminho nao encontrado: {path}")

    if path.is_file():
        suffix = path.suffix.lower()

        if suffix not in SUPPORTED_EXTENSIONS:
            raise ValueError(f"Formato nao suportado: {path.suffix}")

        if suffix == ".pdf":
            text = extract_text_from_pdf(path)
        else:
            text = extract_text_from_txt(path)

        return [Document(source=str(path), text=text)]

    documents: list[Document] = []

    for file_path in sorted(path.iterdir()):
        if not file_path.is_file():
            continue

        suffix = file_path.suffix.lower()

        if suffix not in SUPPORTED_EXTENSIONS:
            continue

        if suffix == ".pdf":
            text = extract_text_from_pdf(file_path)
        else:
            text = extract_text_from_txt(file_path)

        documents.append(Document(source=str(file_path), text=text))

    return documents
