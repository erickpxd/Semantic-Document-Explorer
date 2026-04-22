from __future__ import annotations

import shutil
import tempfile
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from semantic_docs.api.dependencies import PipelineServiceDep, UploadBaseDirectoryDep
from semantic_docs.api.schemas import IndexRequest, SearchRequest

router = APIRouter(tags=["documents"])


@router.post("/index")
def index_documents(
    request: IndexRequest,
    pipeline_service: PipelineServiceDep,
) -> dict[str, object]:
    try:
        return pipeline_service.index_documents(data_directory=request.data_directory)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/index-file")
async def index_file(
    *,
    pipeline_service: PipelineServiceDep,
    upload_directory: UploadBaseDirectoryDep,
    file: UploadFile = File(...),
) -> dict[str, object]:
    suffix = Path(file.filename or "").suffix.lower()

    if suffix not in {".pdf", ".txt"}:
        raise HTTPException(status_code=400, detail="Envie um arquivo PDF ou TXT.")

    upload_directory.mkdir(parents=True, exist_ok=True)
    temporary_directory = Path(
        tempfile.mkdtemp(prefix="semantic-docs-", dir=str(upload_directory))
    )
    target_path = temporary_directory / (file.filename or f"documento{suffix}")

    try:
        with target_path.open("wb") as output_stream:
            shutil.copyfileobj(file.file, output_stream)

        result = pipeline_service.index_documents(data_directory=target_path)
        pipeline_service.replace_source(
            current_source=str(target_path),
            new_source=file.filename or target_path.name,
        )
        result["display_source"] = file.filename or target_path.name
        result["uploaded_file"] = str(target_path)
        result["original_filename"] = file.filename or target_path.name
        return result
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    finally:
        await file.close()


@router.post("/search")
def search(
    request: SearchRequest,
    pipeline_service: PipelineServiceDep,
) -> dict[str, object]:
    try:
        results = pipeline_service.search(
            query=request.query,
            top_k=request.top_k,
            min_score=request.min_score,
        )
        return {
            "query": request.query,
            "top_k": request.top_k,
            "min_score": request.min_score,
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
