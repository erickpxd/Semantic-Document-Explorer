import os

from sklearn.model_selection import train_test_split

from semantic_docs.embeddings import DEFAULT_MODEL_NAME, SentenceTransformerEmbedder
from semantic_docs.ml import DocumentClassifier


def build_labeled_dataset() -> tuple[list[str], list[str]]:
    """Cria um pequeno conjunto rotulado para demonstracao."""
    samples = [
        (
            "Documento relevante sobre embeddings, busca semantica e recuperacao de informacao.",
            "relevante",
        ),
        (
            "Texto explicando similaridade de cosseno, vetores e pesquisa semantica em documentos.",
            "relevante",
        ),
        (
            "Material sobre classificacao de documentos e avaliacao de relevancia com machine learning.",
            "relevante",
        ),
        (
            "Conteudo sobre organizacao de colecoes textuais, chunks e representacoes vetoriais.",
            "relevante",
        ),
        (
            "Exemplo de indexacao semantica com sentence transformers e consultas por significado.",
            "relevante",
        ),
        (
            "Descricao de um sistema para encontrar documentos relacionados a uma pergunta do usuario.",
            "relevante",
        ),
        (
            "Receita de bolo de chocolate com cobertura cremosa e ingredientes caseiros.",
            "nao_relevante",
        ),
        (
            "Guia de jardinagem com dicas de rega, adubacao e cuidados com plantas ornamentais.",
            "nao_relevante",
        ),
        (
            "Artigo sobre futebol, campeonatos regionais e desempenho dos jogadores na temporada.",
            "nao_relevante",
        ),
        (
            "Texto sobre viagens, roteiros turisticos e hospedagem em cidades historicas.",
            "nao_relevante",
        ),
        (
            "Manual basico de culinaria com preparo de massas, molhos e sobremesas simples.",
            "nao_relevante",
        ),
        (
            "Resumo sobre ferramentas de jardinagem, vasos e tipos de solo para cultivo.",
            "nao_relevante",
        ),
    ]

    texts = [text for text, _ in samples]
    labels = [label for _, label in samples]
    return texts, labels


def main() -> None:
    if not os.environ.get("HF_HOME"):
        print("Dica: defina HF_HOME para reaproveitar o cache do modelo em repetidas execucoes.")

    texts, labels = build_labeled_dataset()

    embedder = SentenceTransformerEmbedder(model_name=DEFAULT_MODEL_NAME)
    embeddings = embedder.embed_texts(texts, show_progress_bar=True)

    X_train, X_test, y_train, y_test, train_texts, test_texts = train_test_split(
        embeddings,
        labels,
        texts,
        test_size=0.33,
        random_state=42,
        stratify=labels,
    )

    classifier = DocumentClassifier()
    classifier.fit(X_train, y_train)
    metrics = classifier.evaluate(X_test, y_test)
    predictions = classifier.predict(X_test)
    probabilities = classifier.predict_proba(X_test)
    class_names = [str(class_name) for class_name in classifier.model.classes_]

    print(f"Modelo de embeddings: {DEFAULT_MODEL_NAME}")
    print("Classificador: LogisticRegression")
    print(f"Total de exemplos: {len(texts)}")
    print(f"Treino: {len(X_train)} | Teste: {len(X_test)}")
    print()
    print("Metricas:")
    print(f"Acuracia: {metrics['accuracy']:.4f}")
    print(f"Precisao: {metrics['precision']:.4f}")
    print(f"Recall: {metrics['recall']:.4f}")
    print(f"F1-score: {metrics['f1_score']:.4f}")
    print("Observacao: este conjunto de exemplos e pequeno e serve apenas para demonstracao.")
    print()
    print("Classification report:")
    print(metrics["classification_report"])
    print("Exemplos de previsao:")

    for text, true_label, predicted_label, class_scores in zip(
        test_texts,
        y_test,
        predictions,
        probabilities,
    ):
        print(f"Texto: {text}")
        print(f"Label real: {true_label}")
        print(f"Label previsto: {predicted_label}")
        print(f"Classes: {class_names}")
        print(f"Probabilidades: {class_scores}")
        print("-" * 60)


if __name__ == "__main__":
    main()
