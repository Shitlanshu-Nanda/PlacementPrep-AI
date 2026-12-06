"""Coding preparation endpoints."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/status")
def coding_status():
    return {"module": "coding", "ready": True}
