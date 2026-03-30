import os

from semantic_docs.embeddings import DEFAULT_MODEL_NAME, SentenceTransformerEmbedder
from semantic_docs.ml import DocumentAnomalyDetector


def build_dataset() -> list[str]:
    """Cria um conjunto simples com textos normais e alguns fora do padrao."""
    return [
        "Documento sobre embeddings para representar significado de textos em vetores.",
        "Explicacao de busca semantica com similaridade de cosseno entre documentos.",
        "Descricao de um sistema para recuperar documentos relevantes a partir de uma consulta.",
        "Texto sobre divisao de documentos em chunks para melhorar a indexacao semantica.",
        "Exemplo de uso de sentence transformers em recuperacao de informacao textual.",
        "Material sobre classificacao de relevancia em colecoes de documentos.",
        "Guia de processamento inicial de textos, limpeza e preparacao para embeddings.",
        "Resumo de arquitetura de um sistema de navegacao em documentos usando vetores.",
        "Receita de pao caseiro com fermentacao natural e preparo da massa.",
        "Dicas de jardinagem com poda, adubacao e cuidados com plantas ornamentais.",
    ]


def main() -> None:
    if not os.environ.get("HF_HOME"):
        print("Dica: defina HF_HOME para reaproveitar o cache do modelo em repetidas execucoes.")

    texts = build_dataset()

    embedder = SentenceTransformerEmbedder(model_name=DEFAULT_MODEL_NAME)
    embeddings = embedder.embed_texts(texts, show_progress_bar=True)

    detector = DocumentAnomalyDetector(contamination=0.2)
    detector.fit(embeddings)
    results = detector.detect(embeddings)
    sorted_results = sorted(results, key=lambda item: item.anomaly_score, reverse=True)

    print(f"Modelo de embeddings: {DEFAULT_MODEL_NAME}")
    print("Detector: IsolationForest")
    print(f"Total de textos analisados: {len(texts)}")
    print("Contamination: 0.2")
    print("Interpretacao: quanto maior o anomaly score, mais fora do padrao o texto esta.")
    print()
    print("Resultados ordenados do mais anomalo para o mais normal:")

    for result in sorted_results:
        print(f"Item: {result.item_id}")
        print(f"Label: {result.label}")
        print(f"Decision score: {result.decision_score:.4f}")
        print(f"Anomaly score: {result.anomaly_score:.4f}")
        print(f"Texto: {texts[result.item_id]}")
        print("-" * 60)


if __name__ == "__main__":
    main()
