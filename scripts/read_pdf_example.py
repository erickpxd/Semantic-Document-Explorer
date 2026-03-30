from pathlib import Path
import sys

from semantic_docs.loaders.pdf_loader import extract_text_from_pdf


def main() -> None:
    if len(sys.argv) != 2:
        print("Uso: python3 scripts/read_pdf_example.py caminho/do/arquivo.pdf")
        raise SystemExit(1)

    pdf_path = Path(sys.argv[1])
    extracted_text = extract_text_from_pdf(pdf_path)

    print(f"Arquivo lido: {pdf_path}")
    print(f"Total de caracteres extraidos: {len(extracted_text)}")
    print()
    print("Trecho inicial do texto:")
    print(extracted_text[:2000] or "Nenhum texto encontrado.")


if __name__ == "__main__":
    main()

