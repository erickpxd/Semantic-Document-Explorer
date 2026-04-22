from __future__ import annotations

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    precision_recall_fscore_support,
)


class DocumentClassifier:
    """Classificador simples para embeddings de documentos."""

    def __init__(self, max_iter: int = 1000, random_state: int = 42) -> None:
        self.model = LogisticRegression(max_iter=max_iter, random_state=random_state)
        self.is_trained = False

    def fit(self, embeddings: np.ndarray, labels: list[str] | np.ndarray) -> None:
        """Treina o modelo com embeddings e rótulos."""
        if len(embeddings) == 0:
            raise ValueError("Nenhum embedding foi fornecido para treinamento.")

        if len(embeddings) != len(labels):
            raise ValueError("A quantidade de embeddings deve ser igual a quantidade de labels.")

        self.model.fit(embeddings, labels)
        self.is_trained = True

    def predict(self, embeddings: np.ndarray) -> np.ndarray:
        """Retorna a classe prevista para cada embedding."""
        self._ensure_trained()
        return self.model.predict(embeddings)

    def predict_proba(self, embeddings: np.ndarray) -> np.ndarray:
        """Retorna a probabilidade de cada classe."""
        self._ensure_trained()
        return self.model.predict_proba(embeddings)

    def evaluate(
        self,
        embeddings: np.ndarray,
        labels: list[str] | np.ndarray,
    ) -> dict[str, float | str]:
        """Avalia o modelo com métricas simples."""
        self._ensure_trained()

        predictions = self.predict(embeddings)
        accuracy = accuracy_score(labels, predictions)
        precision, recall, f1, _ = precision_recall_fscore_support(
            labels,
            predictions,
            average="weighted",
            zero_division=0,
        )
        report = classification_report(labels, predictions, zero_division=0)
        matrix = confusion_matrix(labels, predictions, labels=self.model.classes_)

        return {
            "accuracy": float(accuracy),
            "precision": float(precision),
            "recall": float(recall),
            "f1_score": float(f1),
            "classification_report": report,
            "class_labels": [str(label) for label in self.model.classes_],
            "confusion_matrix": matrix.tolist(),
        }

    def _ensure_trained(self) -> None:
        if not self.is_trained:
            raise ValueError("O classificador ainda nao foi treinado.")
