from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.app.config import settings
from backend.app.database import Base, SessionLocal, engine, get_db
from backend.app.routers import analytics_router, auth_router, petitions_router
from backend.app.seed import seed_database
from backend.app.services.triage_service import get_triage_engine


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-powered Citizen Grievance Triage, Summarization, and Semantic Duplicate Detection Engine.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(petitions_router.router)
app.include_router(analytics_router.router)


@app.get("/api/health", tags=["Health"])
def health_check(db: Session = Depends(get_db)):
    db_ok = True
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_ok = False

    triage_engine = get_triage_engine()
    return {
        "status": "ok" if db_ok else "degraded",
        "database": "connected" if db_ok else "error",
        "database_dialect": engine.dialect.name,
        "ml_model_mode": triage_engine.model_mode,
        "ml_embedding_model": triage_engine.metadata.get("embedding_model", "none"),
        "ml_load_error": triage_engine.load_error,
    }
