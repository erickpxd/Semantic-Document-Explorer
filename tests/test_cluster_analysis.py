import numpy as np

from semantic_docs.analysis import DocumentClusterAnalyzer
from semantic_docs.models.document import DocumentChunk


def test_cluster_analysis_builds_projection_and_summaries() -> None:
    items = [
        DocumentChunk(
            source="doc_a.txt",
            chunk_id=0,
            text="embedding vector semantic search retrieval and data pipeline",
        ),
        DocumentChunk(
            source="doc_b.txt",
            chunk_id=1,
            text="machine learning model training embeddings e classificacao",
        ),
        DocumentChunk(
            source="doc_c.txt",
            chunk_id=2,
            text="garden soil flowers watering plants and sunlight",
        ),
        DocumentChunk(
            source="doc_d.txt",
            chunk_id=3,
            text="cooking recipe kitchen oven dessert se butter sugar",
        ),
    ]
    embeddings = np.array(
        [
            [0.95, 0.90],
            [0.88, 0.86],
            [-0.88, -0.92],
            [-0.94, -0.85],
        ],
        dtype=np.float32,
    )

    result = DocumentClusterAnalyzer().analyze(
        items=items,
        embeddings=embeddings,
        min_clusters=2,
        max_clusters=3,
    )

    assert result["cluster_count"] == 2
    assert len(result["clusters"]) == 2
    assert len(result["points"]) == len(items)
    assert all("cluster_name" in cluster for cluster in result["clusters"])
    assert all("x" in point and "y" in point for point in result["points"])
    assert all(" and " not in cluster["cluster_name"] for cluster in result["clusters"])
    assert all(" e " not in cluster["cluster_name"] for cluster in result["clusters"])
    assert all(" se " not in cluster["cluster_name"] for cluster in result["clusters"])
