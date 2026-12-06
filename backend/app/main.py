"""PlacementPrep AI - Main FastAPI Application Factory."""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import api_router
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine, SessionLocal
from app.rag.seed_data import seed_placement_knowledge
from app.utils.logger import logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown lifespan handler."""
    logger.info("Initializing PlacementPrep AI application...")
    
    # Ensure persistent directories exist
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    os.makedirs(settings.CHROMA_PERSIST_DIR, exist_ok=True)
    logger.info(f"Storage directories initialized: UPLOAD_DIR='{settings.UPLOAD_DIR}', CHROMA_DIR='{settings.CHROMA_PERSIST_DIR}'")

    # Initialize relational tables
    Base.metadata.create_all(bind=engine)

    # Automatically seed common placement library (DSA, OS, DBMS, CN, HR)
    db = SessionLocal()
    try:
        seed_placement_knowledge(db=db)
    except Exception as e:
        logger.warning(f"Startup seeding notice: {e}")
    finally:
        db.close()

    yield

    logger.info("Shutting down PlacementPrep AI application...")


app = FastAPI(
    title=settings.APP_NAME,
    description="PlacementPrep AI: Dual-Knowledge RAG and Placement Preparation Platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers
app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/", tags=["Root"])
def root():
    """Root entry point."""
    return {
        "name": settings.APP_NAME,
        "version": "1.0.0",
        "status": "online",
        "docs": "/docs",
        "api_v1": settings.API_V1_PREFIX,
    }
