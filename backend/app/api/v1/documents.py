"""Document management API endpoints for student notes and common placement resources."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_current_active_superuser
from app.db.session import get_db
from app.models.user import User
from app.schemas.document import DocumentListResponse, DocumentResponse
from app.services.document_service import (
    delete_personal_document,
    list_common_documents,
    list_user_documents,
    upload_common_document,
    upload_personal_document,
)

router = APIRouter()


@router.get("/status")
def documents_status():
    """Module health check."""
    return {"module": "documents", "ready": True}


@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Upload a personal student study document (PDF, DOCX, TXT).
    Validates file format, enforces size limits, extracts text, chunks,
    and indexes into ChromaDB with strict user_id metadata filtering.
    """
    doc = await upload_personal_document(file=file, current_user=current_user, db=db)
    return DocumentResponse.model_validate(doc)


@router.get("/", response_model=DocumentListResponse)
def get_user_documents(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve all personal documents belonging to the authenticated student."""
    docs = list_user_documents(current_user=current_user, db=db)
    return DocumentListResponse(
        total=len(docs),
        items=[DocumentResponse.model_validate(d) for d in docs],
    )


@router.delete("/{doc_id}")
def delete_document(
    doc_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Delete a personal document by ID, along with its physical file
    and vector embeddings from ChromaDB. Enforces student ownership.
    """
    delete_personal_document(doc_id=doc_id, current_user=current_user, db=db)
    return {"success": True, "message": f"Document '{doc_id}' deleted successfully."}


@router.get("/common", response_model=DocumentListResponse)
def get_common_documents(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List verified common placement knowledge resources (DSA, OS, DBMS, CN, HR)."""
    docs = list_common_documents(db=db)
    return DocumentListResponse(
        total=len(docs),
        items=[DocumentResponse.model_validate(d) for d in docs],
    )


@router.post("/common/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_common_placement_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Upload a common placement study resource."""
    doc = await upload_common_document(file=file, db=db)
    return DocumentResponse.model_validate(doc)
