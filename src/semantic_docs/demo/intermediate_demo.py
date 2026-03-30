from __future__ import annotations

from dataclasses import dataclass

from sklearn.model_selection import train_test_split

from semantic_docs.embeddings import DEFAULT_MODEL_NAME, SentenceTransformerEmbedder
from semantic_docs.ml import DocumentAnomalyDetector, DocumentClassifier
from semantic_docs.models.document import Document
from semantic_docs.processing.text_chunker import chunk_documents
from semantic_docs.retrieval import SemanticSearchEngine


@dataclass
class DemoExample:
    source: str
    text: str
    label: str


def build_demo_examples() -> list[DemoExample]:
    """Cria exemplos simples para a demonstracao intermediaria."""
    return [
        DemoExample(
            source="doc_01.txt",
            text="Embeddings transformam documentos de uma colecao em vetores numericos para busca semantica.",
            label="relevante",
        ),
        DemoExample(
            source="doc_02.txt",
            text="A similaridade de cosseno compara a consulta do usuario com documentos indexados por embeddings.",
            label="relevante",
        ),
        DemoExample(
            source="doc_03.txt",
            text="Sentence Transformers representam o significado de frases e documentos em uma base textual.",
            label="relevante",
        ),
        DemoExample(
            source="doc_04.txt",
            text="Chunks menores ajudam quando documentos longos precisam ser analisados em partes para busca semantica.",
            label="relevante",
        ),
        DemoExample(
            source="doc_05.txt",
            text="A classificacao com scikit-learn separa documentos relevantes e nao relevantes em uma colecao textual.",
            label="relevante",
        ),
        DemoExample(
            source="doc_06.txt",
            text="Isolation Forest pode identificar documentos fora do padrao em sistemas de busca semantica.",
            label="relevante",
        ),
        DemoExample(
            source="doc_07.txt",
            text="Receita de bolo com farinha, ovos, manteiga, forno e cobertura de chocolate.",
            label="nao_relevante",
        ),
        DemoExample(
            source="doc_08.txt",
            text="Manual de jardinagem com poda de roseiras, irrigacao do solo e adubo para vasos.",
            label="nao_relevante",
        ),
        DemoExample(
            source="doc_09.txt",
            text="Relatorio de campeonato de futebol com gols, tabela, torcida e desempenho do ataque.",
            label="nao_relevante",
        ),
    ]


def build_documents(examples: list[DemoExample]) -> list[Document]:
    return [Document(source=example.source, text=example.text) for example in examples]


def run_intermediate_demo(query: str = "busca semantica com embeddings") -> dict[str, object]:
    """Executa busca, classificacao e deteccao de anomalias em um fluxo unico."""
    examples = build_demo_examples()
    documents = build_documents(examples)

    embedder = SentenceTransformerEmbedder(model_name=DEFAULT_MODEL_NAME)

    chunks = chunk_documents(documents, chunk_size=200, overlap=40)
    chunk_embeddings = embedder.embed_chunks(chunks)

    search_engine = SemanticSearchEngine(embedder=embedder)
    search_engine.index_chunks(chunks=chunks, embeddings=chunk_embeddings)
    search_results = search_engine.search(query=query, top_k=3)

    document_embeddings = embedder.embed_texts([example.text for example in examples])
    labels = [example.label for example in examples]

    X_train, X_test, y_train, y_test, _, test_examples = train_test_split(
        document_embeddings,
        labels,
        examples,
        test_size=0.33,
        random_state=42,
        stratify=labels,
    )

    classifier = DocumentClassifier()
    classifier.fit(X_train, y_train)
    classification_metrics = classifier.evaluate(X_test, y_test)
    classification_predictions = classifier.predict(X_test)
    classification_probabilities = classifier.predict_proba(X_test)
    class_names = [str(class_name) for class_name in classifier.model.classes_]

    anomaly_detector = DocumentAnomalyDetector(contamination=0.22)
    anomaly_detector.fit(document_embeddings)
    anomaly_results = anomaly_detector.detect(document_embeddings)
    sorted_anomalies = sorted(anomaly_results, key=lambda item: item.anomaly_score, reverse=True)

    return {
        "query": query,
        "model_name": DEFAULT_MODEL_NAME,
        "examples": examples,
        "search_results": search_results,
        "classification_metrics": classification_metrics,
        "classification_predictions": classification_predictions,
        "classification_probabilities": classification_probabilities,
        "classification_test_examples": test_examples,
        "classification_class_names": class_names,
        "sorted_anomalies": sorted_anomalies,
    }
