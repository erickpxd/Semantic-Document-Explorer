from __future__ import annotations

from pathlib import Path

from fastapi import HTTPException
from starlette.responses import HTMLResponse


def read_dashboard_page(static_root: Path, filename: str) -> HTMLResponse:
    page_path = static_root / filename

    if not page_path.exists():
        raise HTTPException(status_code=404, detail="Pagina do dashboard nao encontrada.")

    return HTMLResponse(page_path.read_text(encoding="utf-8"))
