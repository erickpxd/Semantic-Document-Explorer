import os

from semantic_docs.demo.intermediate_demo import run_intermediate_demo


def main() -> None:
    if not os.environ.get("HF_HOME"):
        print("Dica: defina HF_HOME para reaproveitar o cache do modelo em repetidas execucoes.")

    results = run_intermediate_demo()

    print("DEMONSTRACAO INTERMEDIARIA")
    print()
    print(f"Modelo de embeddings: {results['model_name']}")
    print(f"Consulta de exemplo: {results['query']}")
    print()

    print("1. Busca semantica")
    for result in results["search_results"]:
        print(f"Arquivo: {result.source}")
        print(f"Chunk ID: {result.chunk_id}")
        print(f"Score: {result.score:.4f}")
        print(f"Trecho: {result.text}")
        print("-" * 60)

    print()
    print("2. Classificacao")
    metrics = results["classification_metrics"]
    print(f"Acuracia: {metrics['accuracy']:.4f}")
    print(f"Precisao: {metrics['precision']:.4f}")
    print(f"Recall: {metrics['recall']:.4f}")
    print(f"F1-score: {metrics['f1_score']:.4f}")
    print("Observacao: o conjunto de demonstracao e pequeno.")
    print()
    print("Exemplos de previsao:")

    for example, prediction, probabilities in zip(
        results["classification_test_examples"],
        results["classification_predictions"],
        results["classification_probabilities"],
    ):
        print(f"Arquivo: {example.source}")
        print(f"Texto: {example.text}")
        print(f"Label real: {example.label}")
        print(f"Label previsto: {prediction}")
        print(f"Classes: {results['classification_class_names']}")
        print(f"Probabilidades: {probabilities}")
        print("-" * 60)

    print()
    print("3. Deteccao de anomalias")
    print("Interpretacao: quanto maior o anomaly score, mais fora do padrao o texto esta.")

    for anomaly in results["sorted_anomalies"][:4]:
        example = results["examples"][anomaly.item_id]
        print(f"Arquivo: {example.source}")
        print(f"Label do detector: {anomaly.label}")
        print(f"Decision score: {anomaly.decision_score:.4f}")
        print(f"Anomaly score: {anomaly.anomaly_score:.4f}")
        print(f"Texto: {example.text}")
        print("-" * 60)


if __name__ == "__main__":
    main()

