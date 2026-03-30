from pathlib import Path

from semantic_docs.models.document import Document


def extract_text_from_txt(txt_path: str | Path, encoding: str = "utf-8") -> str:
    """Le o conteudo de um arquivo TXT."""
    txt_file = Path(txt_path)

    if not txt_file.exists():
        raise FileNotFoundError(f"Arquivo nao encontrado: {txt_file}")

    if txt_file.suffix.lower() != ".txt":
        raise ValueError(f"O arquivo precisa ter extensao .txt: {txt_file}")

    return txt_file.read_text(encoding=encoding).strip()


def load_txt_documents(directory_path: str | Path) -> list[Document]:
    """Carrega todos os arquivos TXT de um diretorio."""
    directory = Path(directory_path)

    if not directory.exists():
        raise FileNotFoundError(f"Diretorio nao encontrado: {directory}")

    documents: list[Document] = []

    for txt_file in sorted(directory.glob("*.txt")):
        documents.append(
            Document(
                source=str(txt_file),
                text=extract_text_from_txt(txt_file),
            )
        )

    return documents

