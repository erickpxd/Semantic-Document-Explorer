from __future__ import annotations

import re
from collections import Counter
from typing import Sequence

import numpy as np
from sklearn.model_selection import train_test_split

from semantic_docs.ml import DocumentClassifier
from semantic_docs.models.document import Document, DocumentChunk


TECHNICAL_TERMS = {
    "ai",
    "algorithm",
    "algorithms",
    "anomaly",
    "api",
    "apis",
    "classification",
    "classifier",
    "classifiers",
    "cluster",
    "clustering",
    "cosine",
    "data",
    "dataset",
    "datasets",
    "deep",
    "detection",
    "document",
    "documents",
    "embedding",
    "embeddings",
    "evaluation",
    "feature",
    "features",
    "inference",
    "indexing",
    "learning",
    "machine",
    "metric",
    "metrics",
    "ml",
    "model",
    "models",
    "natural",
    "neural",
    "nlp",
    "pipeline",
    "pipelines",
    "python",
    "quality",
    "regression",
    "retrieval",
    "search",
    "semantic",
    "statistics",
    "text",
    "training",
    "transformer",
    "validation",
    "vector",
    "vectors",
}


class DomainQualityAnalyzer:
    """Avalia a qualidade do corpus com rotulos fracos adaptados ao dominio."""

    def __init__(
        self,
        technical_terms: set[str] | None = None,
        high_quality_threshold: float = 0.45,
    ) -> None:
        self.technical_terms = technical_terms or TECHNICAL_TERMS
        self.high_quality_threshold = high_quality_threshold

    def analyze(
        self,
        items: Sequence[Document | DocumentChunk],
        embeddings: np.ndarray,
    ) -> dict[str, object]:
        if not items:
            raise ValueError("Nenhum item foi fornecido para analise de qualidade.")

        if len(items) != len(embeddings):
            raise ValueError("A quantidade de itens deve ser igual a quantidade de embeddings.")

        embeddings_array = np.asarray(embeddings, dtype=np.float32)
        heuristic_assessments = [self._assess_text(item.text) for item in items]
        heuristic_labels = [
            str(assessment["heuristic_label"]) for assessment in heuristic_assessments
        ]

        model_payload = self._fit_quality_model(
            embeddings=embeddings_array,
            labels=heuristic_labels,
        )

        predictions = model_payload["predictions"]
        confidences = model_payload["confidences"]

        results = []

        for index, assessment in enumerate(heuristic_assessments):
            results.append(
                {
                    "item_id": index,
                    "source": items[index].source,
                    "chunk_id": getattr(items[index], "chunk_id", None),
                    "quality_score": float(assessment["quality_score"]),
                    "heuristic_label": assessment["heuristic_label"],
                    "predicted_label": predictions[index],
                    "confidence": float(confidences[index]),
                    "technical_term_hits": int(assessment["technical_term_hits"]),
                    "token_count": int(assessment["token_count"]),
                    "reasons": assessment["reasons"],
                    "text_preview": self._preview_text(items[index].text),
                }
            )

        predicted_labels = [str(item["predicted_label"]) for item in results]

        return {
            "model_name": "Regressao Logistica",
            "strategy": model_payload["strategy"],
            "evaluation": model_payload["evaluation"],
            "evaluation_message": model_payload["evaluation_message"],
            "quality_threshold": self.high_quality_threshold,
            "label_distribution": dict(Counter(predicted_labels)),
            "items": results,
        }

    def _fit_quality_model(
        self,
        embeddings: np.ndarray,
        labels: list[str],
    ) -> dict[str, object]:
        label_counts = Counter(labels)

        if len(label_counts) < 2:
            return {
                "strategy": "heuristic_only_single_class",
                "evaluation": None,
                "evaluation_message": (
                    "Nao houve diversidade de classes suficiente para avaliar o classificador."
                ),
                "predictions": labels,
                "confidences": [1.0 for _ in labels],
            }

        evaluation = self._evaluate_if_possible(embeddings=embeddings, labels=labels)

        classifier = DocumentClassifier(max_iter=2000)
        classifier.fit(embeddings, labels)
        predictions = classifier.predict(embeddings).tolist()
        probabilities = classifier.predict_proba(embeddings)
        class_names = [str(class_name) for class_name in classifier.model.classes_]
        confidences = []

        for row, prediction in zip(probabilities, predictions):
            class_index = class_names.index(str(prediction))
            confidences.append(float(row[class_index]))

        return {
            "strategy": "weak_supervision_with_embeddings",
            "evaluation": evaluation,
            "evaluation_message": (
                "Metricas calculadas em divisao treino/teste."
                if evaluation is not None
                else "Nao havia amostras suficientes para uma avaliacao confiavel."
            ),
            "predictions": [str(prediction) for prediction in predictions],
            "confidences": confidences,
        }

    def _evaluate_if_possible(
        self,
        embeddings: np.ndarray,
        labels: list[str],
    ) -> dict[str, float | str] | None:
        label_counts = Counter(labels)

        if len(labels) < 8 or min(label_counts.values()) < 2:
            return None

        try:
            X_train, X_test, y_train, y_test = train_test_split(
                embeddings,
                labels,
                test_size=0.33,
                random_state=42,
                stratify=labels,
            )
        except ValueError:
            return None

        classifier = DocumentClassifier(max_iter=2000)
        classifier.fit(X_train, y_train)
        return classifier.evaluate(X_test, y_test)

    def _assess_text(self, text: str) -> dict[str, object]:
        tokens = re.findall(r"[a-zA-Z][a-zA-Z0-9_-]*", text.lower())
        token_count = len(tokens)
        technical_term_hits = sum(token in self.technical_terms for token in tokens)

        technical_score = min(technical_term_hits / 8, 1.0)
        length_score = min(token_count / 80, 1.0)

        newline_count = text.count("\n")
        bullet_count = text.count("- ") + text.count("* ")
        sentence_markers = sum(text.count(marker) for marker in ".!?")
        structure_score = min(
            (newline_count + bullet_count * 2 + sentence_markers * 0.5) / 10,
            1.0,
        )

        alpha_count = sum(character.isalpha() for character in text)
        printable_count = sum(character.isalnum() or character.isspace() for character in text)
        alpha_ratio = alpha_count / max(len(text), 1)
        noise_ratio = 1.0 - (printable_count / max(len(text), 1))
        noise_score = max(0.0, min(1.0, 1.0 - (noise_ratio * 3)))

        if alpha_ratio < 0.45:
            noise_score *= 0.5

        quality_score = (
            technical_score * 0.45
            + length_score * 0.25
            + structure_score * 0.20
            + noise_score * 0.10
        )
        heuristic_label = (
            "alta_qualidade"
            if quality_score >= self.high_quality_threshold
            else "revisar"
        )

        reasons: list[str] = []

        if technical_score >= 0.35:
            reasons.append("vocabulario tecnico consistente com o dominio")
        else:
            reasons.append("baixo sinal tecnico para o dominio escolhido")

        if length_score >= 0.50:
            reasons.append("texto com contexto suficiente para embeddings")
        else:
            reasons.append("texto curto demais para contexto semantico estavel")

        if structure_score >= 0.35:
            reasons.append("estrutura textual adequada para busca e clusterizacao")
        else:
            reasons.append("pouca estrutura textual para navegacao semantica")

        if noise_score < 0.60:
            reasons.append("presenca de ruido acima do ideal")

        return {
            "quality_score": float(quality_score),
            "heuristic_label": heuristic_label,
            "technical_term_hits": technical_term_hits,
            "token_count": token_count,
            "reasons": reasons,
        }

    def _preview_text(self, text: str, max_length: int = 180) -> str:
        compact = " ".join(text.split())

        if len(compact) <= max_length:
            return compact

        return compact[: max_length - 3].rstrip() + "..."
