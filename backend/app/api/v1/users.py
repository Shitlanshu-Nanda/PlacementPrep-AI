"""Users and Dashboard API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.chat import ChatSession
from app.models.document import Document
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdate

router = APIRouter()


@router.get("/status")
def users_status():
    """Module health check."""
    return {"module": "users", "ready": True}


@router.get("/profile", response_model=UserResponse)
def get_profile(current_user: User = Depends(get_current_user)):
    """Retrieve full profile details for the authenticated user."""
    return UserResponse.model_validate(current_user)


@router.put("/profile", response_model=UserResponse)
def update_profile(
    profile_in: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update student target role, college, bio, and display name."""
    if profile_in.full_name is not None:
        current_user.full_name = profile_in.full_name
    if profile_in.target_role is not None:
        current_user.target_role = profile_in.target_role
    if profile_in.college is not None:
        current_user.college = profile_in.college
    if profile_in.bio is not None:
        current_user.bio = profile_in.bio

    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    return UserResponse.model_validate(current_user)


@router.get("/dashboard")
def get_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve aggregated dashboard metrics for the student."""
    user_doc_count = db.query(Document).filter(
        Document.user_id == current_user.id,
        Document.source_type == "personal",
    ).count()

    common_doc_count = db.query(Document).filter(
        Document.source_type == "common",
    ).count()

    chat_session_count = db.query(ChatSession).filter(
        ChatSession.user_id == current_user.id,
    ).count()

    return {
        "user": {
            "id": current_user.id,
            "full_name": current_user.full_name,
            "email": current_user.email,
            "target_role": current_user.target_role,
            "college": current_user.college,
        },
        "stats": {
            "uploaded_documents": user_doc_count,
            "placement_resources": common_doc_count,
            "active_chat_sessions": chat_session_count,
            "mock_interviews_completed": 0,
            "coding_challenges_solved": 0,
            "quizzes_completed": 0,
            "readiness_score": 68 if user_doc_count > 0 else 45,
        },
    }
