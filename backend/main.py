"""
FastAPI Application Entrypoint — Interview Intelligence Platform

Startup sequence:
  1. Configure logging
  2. Create database tables
  3. Register all routers
  4. Configure CORS for React frontend
"""

import logging
import sys

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from database import create_tables
from routers import upload, analyze, interview, results

# ── Logging Configuration ──────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
# Suppress overly verbose third-party debug noise
logging.getLogger("httpx").setLevel(logging.INFO)
logging.getLogger("httpcore").setLevel(logging.INFO)
logging.getLogger("chromadb").setLevel(logging.INFO)
logging.getLogger("crewai").setLevel(logging.INFO)
logging.getLogger("litellm").setLevel(logging.WARNING)
logging.getLogger("openai").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)

# ── FastAPI App ────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Interview Intelligence Platform",
    description=(
        "Multi-Agent Interview Intelligence Platform powered by CrewAI, Ollama, "
        "ChromaDB, and FastAPI. Analyzes resumes, identifies skill gaps, and conducts "
        "personalized AI-driven interviews."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS ───────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Startup ────────────────────────────────────────────────────────────────────
@app.on_event("startup")
def on_startup():
    logger.info("=" * 60)
    logger.info("  Interview Intelligence Platform — Starting Up")
    logger.info("  Model:    %s", settings.ollama_model)
    logger.info("  Ollama:   %s", settings.ollama_base_url)
    logger.info("  DB:       %s", settings.database_url.split("@")[-1])  # hide credentials
    logger.info("=" * 60)

    logger.info("Creating database tables...")
    create_tables()
    logger.info("Database tables ready.")


# ── Routers ────────────────────────────────────────────────────────────────────
app.include_router(upload.router)
app.include_router(analyze.router)
app.include_router(interview.router)
app.include_router(results.router)


# ── Health Check ───────────────────────────────────────────────────────────────
@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "service": "Interview Intelligence Platform",
        "version": "1.0.0",
        "model": settings.ollama_model,
    }


# ── Root ───────────────────────────────────────────────────────────────────────
@app.get("/", tags=["Root"])
def root():
    return {
        "message": "Interview Intelligence Platform API",
        "docs": "/docs",
        "health": "/health",
    }
