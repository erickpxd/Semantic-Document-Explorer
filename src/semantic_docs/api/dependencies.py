from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Annotated

from fastapi import Depends

from semantic_docs.services.document_pipeline import DocumentPipelineService

pipeline_service = DocumentPipelineService()
static_root = Path(__file__).resolve().parent / "static"
upload_base_directory = Path(tempfile.gettempdir()) / "semantic_docs_uploads"


def get_pipeline_service() -> DocumentPipelineService:
    return pipeline_service


def get_static_root() -> Path:
    return static_root


def get_upload_base_directory() -> Path:
    return upload_base_directory


PipelineServiceDep = Annotated[DocumentPipelineService, Depends(get_pipeline_service)]
StaticRootDep = Annotated[Path, Depends(get_static_root)]
UploadBaseDirectoryDep = Annotated[Path, Depends(get_upload_base_directory)]
