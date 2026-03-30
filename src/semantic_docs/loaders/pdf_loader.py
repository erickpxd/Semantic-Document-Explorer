from pathlib import Path

from pypdf import PdfReader
from semantic_docs.models.document import Document


def extract_text_from_pdf(pdf_path: str | Path) -> str:
    """Extrai texto de um arquivo PDF e junta o conteudo de todas as paginas."""
    pdf_file = Path(pdf_path)

    if not pdf_file.exists():
        raise FileNotFoundError(f"Arquivo nao encontrado: {pdf_file}")

    if pdf_file.suffix.lower() != ".pdf":
        raise ValueError(f"O arquivo precisa ter extensao .pdf: {pdf_file}")

    reader = PdfReader(str(pdf_file))
    pages_text: list[str] = []

    for page_number, page in enumerate(reader.pages, start=1):
        extracted = page.extract_text() or ""
        cleaned = extracted.strip()

        if cleaned:
            pages_text.append(f"[Pagina {page_number}]\n{cleaned}")

    return "\n\n".join(pages_text)


def load_pdf_documents(directory_path: str | Path) -> list[Document]:
    """Carrega todos os PDFs de um diretorio."""
    directory = Path(directory_path)

    if not directory.exists():
        raise FileNotFoundError(f"Diretorio nao encontrado: {directory}")

    documents: list[Document] = []

    for pdf_file in sorted(directory.glob("*.pdf")):
        documents.append(Document(source=str(pdf_file), text=extract_text_from_pdf(pdf_file)))

    return documents

