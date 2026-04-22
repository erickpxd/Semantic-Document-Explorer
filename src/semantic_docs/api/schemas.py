from __future__ import annotations

from pydantic import BaseModel, Field


class IndexRequest(BaseModel):
    data_directory: str = Field(default="data/raw")


class SearchRequest(BaseModel):
    query: str
    top_k: int = Field(default=5, ge=1, le=20)
    min_score: float = Field(default=0.0, ge=0.0, le=1.0)


class AnomalyRequest(BaseModel):
    contamination: float = Field(default=0.2, gt=0.0, lt=0.5)


class ClusterRequest(BaseModel):
    min_clusters: int = Field(default=2, ge=2, le=12)
    max_clusters: int = Field(default=8, ge=2, le=20)
    top_terms: int = Field(default=5, ge=1, le=10)
    prefer_chunks: bool = True


class QualityRequest(BaseModel):
    prefer_chunks: bool = True


class AnalysisOverviewRequest(BaseModel):
    query: str | None = None
    top_k: int = Field(default=5, ge=1, le=20)
    min_score: float = Field(default=0.0, ge=0.0, le=1.0)
    contamination: float = Field(default=0.2, gt=0.0, lt=0.5)
    min_clusters: int = Field(default=2, ge=2, le=12)
    max_clusters: int = Field(default=8, ge=2, le=20)
    top_terms: int = Field(default=5, ge=1, le=10)
