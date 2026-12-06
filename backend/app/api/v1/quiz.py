"""Quiz & Assessment endpoints."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/status")
def quiz_status():
    return {"module": "quiz", "ready": True}
