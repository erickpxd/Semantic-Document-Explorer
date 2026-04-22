from __future__ import annotations

from fastapi import APIRouter

from semantic_docs.api.dependencies import PipelineServiceDep

router = APIRouter(tags=["system"])


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/status")
def status(pipeline_service: PipelineServiceDep) -> dict[str, object]:
    return pipeline_service.get_status()
