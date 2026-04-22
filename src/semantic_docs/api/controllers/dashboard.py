from __future__ import annotations

from fastapi import APIRouter
from starlette.responses import HTMLResponse

from semantic_docs.api.dependencies import StaticRootDep
from semantic_docs.api.views import read_dashboard_page

router = APIRouter(tags=["dashboard"], include_in_schema=False)


@router.get("/dashboard", response_class=HTMLResponse)
def dashboard(static_root: StaticRootDep) -> HTMLResponse:
    return read_dashboard_page(static_root, "overview.html")


@router.get("/dashboard/overview", response_class=HTMLResponse)
def dashboard_overview(static_root: StaticRootDep) -> HTMLResponse:
    return read_dashboard_page(static_root, "overview.html")


@router.get("/dashboard/indexing", response_class=HTMLResponse)
def dashboard_indexing(static_root: StaticRootDep) -> HTMLResponse:
    return read_dashboard_page(static_root, "indexing.html")


@router.get("/dashboard/search", response_class=HTMLResponse)
def dashboard_search(static_root: StaticRootDep) -> HTMLResponse:
    return read_dashboard_page(static_root, "search.html")


@router.get("/dashboard/analysis", response_class=HTMLResponse)
def dashboard_analysis(static_root: StaticRootDep) -> HTMLResponse:
    return read_dashboard_page(static_root, "analysis.html")
