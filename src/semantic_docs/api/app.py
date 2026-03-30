from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from semantic_docs.demo.intermediate_demo import run_intermediate_demo
from semantic_docs.services.document_pipeline import DocumentPipelineService


class IndexRequest(BaseModel):
    data_directory: str = Field(default="data/raw")


class SearchRequest(BaseModel):
    query: str
    top_k: int = Field(default=5, ge=1, le=20)


class AnomalyRequest(BaseModel):
    contamination: float = Field(default=0.2, gt=0.0, lt=0.5)


app = FastAPI(
    title="Semantic Document Explorer API",
    description="API minima do projeto ate a semana 4: ingestao, busca semantica e controle de qualidade.",
    version="0.1.0",
)

pipeline_service = DocumentPipelineService()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/status")
def status() -> dict[str, int | str | bool]:
    return pipeline_service.get_status()


@app.post("/index")
def index_documents(request: IndexRequest) -> dict[str, int | str]:
    try:
        return pipeline_service.index_documents(data_directory=request.data_directory)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/search")
def search(request: SearchRequest) -> dict[str, object]:
    try:
        results = pipeline_service.search(query=request.query, top_k=request.top_k)
        return {
            "query": request.query,
            "top_k": request.top_k,
            "results": [
                {
                    "source": result.source,
                    "chunk_id": result.chunk_id,
                    "score": result.score,
                    "text": result.text,
                }
                for result in results
            ],
        }
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/anomalies")
def anomalies(request: AnomalyRequest) -> dict[str, object]:
    try:
        results = pipeline_service.detect_anomalies(contamination=request.contamination)
        return {
            "contamination": request.contamination,
            "results": results,
        }
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/demo/intermediate")
def intermediate_demo() -> dict[str, object]:
    try:
        data = run_intermediate_demo()
        return {
            "query": data["query"],
            "model_name": data["model_name"],
            "search_results": [
                {
                    "source": result.source,
                    "chunk_id": result.chunk_id,
                    "score": result.score,
                    "text": result.text,
                }
                for result in data["search_results"]
            ],
            "classification_metrics": data["classification_metrics"],
            "classification_class_names": data["classification_class_names"],
            "classification_examples": [
                {
                    "source": example.source,
                    "text": example.text,
                    "label": example.label,
                    "predicted_label": str(prediction),
                    "probabilities": [float(score) for score in probabilities],
                }
                for example, prediction, probabilities in zip(
                    data["classification_test_examples"],
                    data["classification_predictions"],
                    data["classification_probabilities"],
                )
            ],
            "anomalies": [
                {
                    "item_id": anomaly.item_id,
                    "label": anomaly.label,
                    "decision_score": anomaly.decision_score,
                    "anomaly_score": anomaly.anomaly_score,
                    "source": data["examples"][anomaly.item_id].source,
                    "text": data["examples"][anomaly.item_id].text,
                }
                for anomaly in data["sorted_anomalies"]
            ],
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
