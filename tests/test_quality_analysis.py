import numpy as np

from semantic_docs.analysis import DomainQualityAnalyzer
from semantic_docs.models.document import DocumentChunk


def test_quality_analysis_returns_labels_and_scores() -> None:
    items = [
        DocumentChunk(
            source="doc_a.txt",
            chunk_id=0,
            text=(
                "Machine learning embeddings improve semantic search and retrieval. "
                "The model pipeline includes training, evaluation, and vector indexing."
            ),
        ),
        DocumentChunk(
            source="doc_b.txt",
            chunk_id=1,
            text=(
                "The classifier uses metrics, dataset validation, and anomaly detection "
                "to improve document quality in the pipeline."
            ),
        ),
        DocumentChunk(
            source="doc_c.txt",
            chunk_id=2,
            text="Cake recipe with sugar, oven, frosting, and butter.",
        ),
        DocumentChunk(
            source="doc_d.txt",
            chunk_id=3,
            text="Short note about flowers and gardening tools.",
        ),
    ]
    embeddings = np.array(
        [
            [0.92, 0.85],
            [0.88, 0.81],
            [-0.74, -0.69],
            [-0.82, -0.77],
        ],
        dtype=np.float32,
    )

    result = DomainQualityAnalyzer().analyze(items=items, embeddings=embeddings)
    labels = {item["predicted_label"] for item in result["items"]}

    assert len(result["items"]) == len(items)
    assert "alta_qualidade" in labels
    assert "revisar" in labels
    assert all(0.0 <= item["quality_score"] <= 1.0 for item in result["items"])
