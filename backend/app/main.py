"""
MediSense-AI FastAPI application entry point.
"""
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from app.config import get_settings
from app.database import close_connection
from app.routes import auth, assessment, vitals, history, chat

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create upload directory on startup
    Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
    yield
    await close_connection()


app = FastAPI(
    title="MediSense-AI API",
    description=(
        "AI-powered multimodal healthcare assistant API. "
        "Provides symptom analysis, medical image processing, vital-sign monitoring, "
        "and intelligent health guidance."
    ),
    version=settings.APP_VERSION,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    lifespan=lifespan,
)

# ─── CORS ────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Routes ──────────────────────────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(assessment.router)
app.include_router(vitals.router)
app.include_router(history.router)
app.include_router(chat.router)

# ─── Static file serving for uploads (not for sensitive health images in prod) ─
uploads_path = Path(settings.UPLOAD_DIR)
uploads_path.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(uploads_path)), name="uploads")


@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }
