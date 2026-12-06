"""Mock Interview endpoints."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/status")
def interview_status():
    return {"module": "interview", "ready": True}
