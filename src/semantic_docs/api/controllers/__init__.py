from semantic_docs.api.controllers.analysis import router as analysis_router
from semantic_docs.api.controllers.dashboard import router as dashboard_router
from semantic_docs.api.controllers.documents import router as documents_router
from semantic_docs.api.controllers.system import router as system_router

routers = [
    system_router,
    dashboard_router,
    documents_router,
    analysis_router,
]
