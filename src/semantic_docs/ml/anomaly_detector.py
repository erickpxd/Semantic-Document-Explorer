from __future__ import annotations

import numpy as np
from sklearn.ensemble import IsolationForest

from semantic_docs.models.document import AnomalyResult


class DocumentAnomalyDetector:
    """Detecta documentos fora do padrao usando Isolation Forest."""

    def __init__(
        self,
        contamination: float = 0.2,
        n_estimators: int = 100,
        random_state: int = 42,
    ) -> None:
        self.model = IsolationForest(
            contamination=contamination,
            n_estimators=n_estimators,
            random_state=random_state,
        )
        self.is_trained = False

    def fit(self, embeddings: np.ndarray) -> None:
        """Treina o detector com embeddings."""
        if len(embeddings) < 2:
            raise ValueError("Sao necessarios pelo menos 2 embeddings para detectar anomalias.")

        self.model.fit(embeddings)
        self.is_trained = True

    def predict(self, embeddings: np.ndarray) -> np.ndarray:
        """Retorna 1 para normal e -1 para anomalia."""
        self._ensure_trained()
        return self.model.predict(embeddings)

    def decision_function(self, embeddings: np.ndarray) -> np.ndarray:
        """Retorna score de decisao: maior tende a ser mais normal."""
        self._ensure_trained()
        return self.model.decision_function(embeddings)

    def detect(self, embeddings: np.ndarray) -> list[AnomalyResult]:
        """Retorna resultados interpretaveis para cada embedding."""
        predictions = self.predict(embeddings)
        decision_scores = self.decision_function(embeddings)
        anomaly_scores = decision_scores.max() - decision_scores

        results: list[AnomalyResult] = []

        for index, (prediction, decision_score, anomaly_score) in enumerate(
            zip(predictions, decision_scores, anomaly_scores)
        ):
            label = "anomalia" if prediction == -1 else "normal"
            results.append(
                AnomalyResult(
                    item_id=index,
                    label=label,
                    decision_score=float(decision_score),
                    anomaly_score=float(anomaly_score),
                )
            )

        return results

    def _ensure_trained(self) -> None:
        if not self.is_trained:
            raise ValueError("O detector de anomalias ainda nao foi treinado.")
