"""API v1 router aggregator."""

from fastapi import APIRouter

from app.api.v1 import (
    auth,
    users,
    documents,
    rag,
    resume,
    interview,
    coding,
    quiz,
)

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["Users & Dashboard"])
api_router.include_router(documents.router, prefix="/documents", tags=["Documents"])
api_router.include_router(rag.router, prefix="/rag", tags=["Dual-Knowledge RAG"])
api_router.include_router(resume.router, prefix="/resume", tags=["Resume Analyzer"])
api_router.include_router(interview.router, prefix="/interview", tags=["Mock Interview"])
api_router.include_router(coding.router, prefix="/coding", tags=["Coding Preparation"])
api_router.include_router(quiz.router, prefix="/quiz", tags=["Quiz & Assessment"])


@api_router.get("/health", tags=["Health"])
def health_check():
    """Service health check endpoint."""
    return {"status": "healthy", "service": "PlacementPrep AI Backend"}
