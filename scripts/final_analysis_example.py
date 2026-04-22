from __future__ import annotations

import json
import sys
from pathlib import Path

from semantic_docs.services.document_pipeline import DocumentPipelineService


def main() -> None:
    data_directory = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/raw")
    query = sys.argv[2] if len(sys.argv) > 2 else "machine learning embeddings"
    output_path = Path("data/processed/final_analysis_report.json")

    service = DocumentPipelineService(data_directory=data_directory)
    indexing_result = service.index_documents(data_directory=data_directory)
    analysis_result = service.run_full_analysis(query=query)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(analysis_result, ensure_ascii=True, indent=2),
        encoding="utf-8",
    )

    print("Indexacao concluida:")
    print(
        f"- documentos: {indexing_result['documents_indexed']}"
        f" | chunks: {indexing_result['chunks_indexed']}"
        f" | dimensao: {indexing_result['embedding_dimension']}"
    )
    print("Resumo da analise:")
    print(f"- clusters: {analysis_result['clusters']['cluster_count']}")
    print(f"- itens de qualidade: {len(analysis_result['quality']['items'])}")
    print(f"- anomalias avaliadas: {len(analysis_result['anomalies'])}")
    print(f"- resultados de busca: {len(analysis_result['search'])}")
    print(f"- relatorio salvo em: {output_path}")


if __name__ == "__main__":
    main()
