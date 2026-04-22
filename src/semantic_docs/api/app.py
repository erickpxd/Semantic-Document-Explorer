from __future__ import annotations

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from semantic_docs.api.controllers import routers
from semantic_docs.api.dependencies import static_root


def create_app() -> FastAPI:
    """Monta a aplicacao FastAPI com uma composicao fina."""
    app = FastAPI(
        title="Semantic Document Explorer API",
        description=(
            "API completa do capstone: ingestao, busca, persistencia vetorial, "
            "clusterizacao, visualizacao e controle de qualidade."
        ),
        version="0.2.0",
    )

    app.mount("/dashboard-assets", StaticFiles(directory=static_root), name="dashboard-assets")

    for router in routers:
        app.include_router(router)

    return app


app = create_app()
