from dataclasses import dataclass


@dataclass
class Document:
    source: str
    text: str


@dataclass
class DocumentChunk:
    source: str
    chunk_id: int
    text: str


@dataclass
class SearchResult:
    source: str
    chunk_id: int
    text: str
    score: float


@dataclass
class AnomalyResult:
    item_id: int
    label: str
    decision_score: float
    anomaly_score: float
