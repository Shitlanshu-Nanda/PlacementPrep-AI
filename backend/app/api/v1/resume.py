"""Resume Analyzer endpoints."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/status")
def resume_status():
    return {"module": "resume", "ready": True}
