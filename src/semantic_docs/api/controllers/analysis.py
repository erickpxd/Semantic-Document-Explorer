from __future__ import annotations

from fastapi import APIRouter, HTTPException

from semantic_docs.api.dependencies import PipelineServiceDep
from semantic_docs.api.schemas import (
    AnalysisOverviewRequest,
    AnomalyRequest,
    ClusterRequest,
    QualityRequest,
)

router = APIRouter(tags=["analysis"])


@router.post("/anomalies")
def anomalies(
    request: AnomalyRequest,
    pipeline_service: PipelineServiceDep,
) -> dict[str, object]:
    try:
        results = pipeline_service.detect_anomalies(contamination=request.contamination)
        return {
            "contamination": request.contamination,
            "results": results,
        }
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/clusters")
def clusters(
    request: ClusterRequest,
    pipeline_service: PipelineServiceDep,
) -> dict[str, object]:
    try:
        return pipeline_service.analyze_clusters(
            min_clusters=request.min_clusters,
            max_clusters=request.max_clusters,
            top_terms=request.top_terms,
            prefer_chunks=request.prefer_chunks,
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/quality")
def quality(
    request: QualityRequest,
    pipeline_service: PipelineServiceDep,
) -> dict[str, object]:
    try:
        return pipeline_service.assess_quality(prefer_chunks=request.prefer_chunks)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/analysis/overview")
def analysis_overview(
    request: AnalysisOverviewRequest,
    pipeline_service: PipelineServiceDep,
) -> dict[str, object]:
    try:
        return pipeline_service.run_full_analysis(
            query=request.query,
            top_k=request.top_k,
            min_score=request.min_score,
            contamination=request.contamination,
            min_clusters=request.min_clusters,
            max_clusters=request.max_clusters,
            top_terms=request.top_terms,
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/analysis/cache/{name}")
def analysis_cache(
    name: str,
    pipeline_service: PipelineServiceDep,
) -> dict[str, object]:
    payload = pipeline_service.get_cached_analysis(name)

    if payload is None:
        raise HTTPException(status_code=404, detail="Analise ainda nao disponivel.")

    return payload
