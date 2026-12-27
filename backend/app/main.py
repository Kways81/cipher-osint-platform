from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import (
    alerts,
    auth,
    cases,
    entities,
    intel,
    osint,
    relationships,
    stats,
)
from app.routers.analytics import router as analytics_router
from app.routers.notes import router as notes_router

app = FastAPI(title="CIPHER API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/v1")
app.include_router(cases.router, prefix="/api/v1")
app.include_router(entities.router, prefix="/api/v1")
app.include_router(relationships.router, prefix="/api/v1")
app.include_router(intel.router, prefix="/api/v1")
app.include_router(alerts.router, prefix="/api/v1")
app.include_router(stats.router, prefix="/api/v1")
app.include_router(osint.router, prefix="/api/v1")
app.include_router(analytics_router, prefix="/api/v1")
app.include_router(notes_router, prefix="/api/v1")

@app.get("/api/v1/health")
def health():
    return {"status": "ok"}
