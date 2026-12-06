"""Document service managing upload validation, text extraction, vectorization, and deletion."""

import os
import uuid
from typing import List, Optional
from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import EntityNotFoundException, FileProcessingException
from app.models.document import Document
from app.models.user import User
from app.rag.text_extractor import extract_and_chunk_file
from app.rag.vector_store import add_chunks_to_collection, delete_personal_doc_vectors
from app.utils.file_validator import validate_file_extension, validate_file_size
from app.utils.logger import logger


async def upload_personal_document(
    file: UploadFile,
    current_user: User,
    db: Session,
) -> Document:
    """
    Validate, store, extract, chunk, and vectorize a personal student study document.
    Enforces user_id metadata filtering and size/extension validation.
    """
    # 1. Extension Validation
    valid_ext, ext = validate_file_extension(file.filename)
    if not valid_ext:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=ext,
        )

    # 2. Size Validation
    content = await file.read()
    valid_size, size_msg = validate_file_size(len(content))
    if not valid_size:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=size_msg,
        )

    # 3. Save File to User Upload Directory
    user_upload_dir = os.path.join(settings.UPLOAD_DIR, current_user.id)
    os.makedirs(user_upload_dir, exist_ok=True)
    doc_id = str(uuid.uuid4())
    safe_filename = f"{doc_id}_{file.filename}"
    file_path = os.path.join(user_upload_dir, safe_filename)

    with open(file_path, "wb") as f:
        f.write(content)

    total_pages = 1
    if ext == ".pdf":
        try:
            import pypdf
            reader = pypdf.PdfReader(file_path)
            total_pages = len(reader.pages) or 1
        except Exception:
            total_pages = 1

    # 4. Create Database Record
    doc = Document(
        id=doc_id,
        user_id=current_user.id,
        filename=file.filename,
        file_path=file_path,
        file_size=len(content),
        file_type=ext,
        source_type="personal",
        total_pages=total_pages,
        chunk_count=0,
        is_processed=False,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    # 5. Extract and Chunk Text
    try:
        chunks = extract_and_chunk_file(
            file_path=file_path,
            filename=file.filename,
            doc_id=doc.id,
            user_id=current_user.id,
            source_type="personal",
        )

        if chunks:
            chunk_ids = [c.chunk_id for c in chunks]
            chunk_texts = [c.text for c in chunks]
            chunk_metas = [c.metadata for c in chunks]

            # 6. Vectorize & Index in ChromaDB Personal Collection
            add_chunks_to_collection(
                collection_name="personal_documents",
                ids=chunk_ids,
                documents=chunk_texts,
                metadatas=chunk_metas,
            )

        doc.chunk_count = len(chunks)
        doc.is_processed = True
        db.commit()
        db.refresh(doc)
        logger.info(f"Successfully processed document '{file.filename}' with {len(chunks)} chunks for user='{current_user.id}'")
        return doc

    except Exception as e:
        logger.error(f"Failed to process and vectorize document '{file.filename}': {e}")
        db.rollback()
        raise FileProcessingException(f"Failed to process and index document: {str(e)}")


def list_user_documents(current_user: User, db: Session) -> List[Document]:
    """Retrieve all personal documents owned by the authenticated student."""
    return (
        db.query(Document)
        .filter(Document.user_id == current_user.id, Document.source_type == "personal")
        .order_by(Document.created_at.desc())
        .all()
    )


def list_common_documents(db: Session) -> List[Document]:
    """Retrieve all verified common placement resources."""
    return (
        db.query(Document)
        .filter(Document.source_type == "common")
        .order_by(Document.filename.asc())
        .all()
    )


def delete_personal_document(
    doc_id: str,
    current_user: User,
    db: Session,
) -> bool:
    """
    Delete a personal document, its underlying file, and all associated ChromaDB vector chunks.
    Enforces user_id check to prevent deleting documents belonging to other users.
    """
    doc = (
        db.query(Document)
        .filter(Document.id == doc_id, Document.user_id == current_user.id)
        .first()
    )
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document with id '{doc_id}' not found in your collection.",
        )

    # 1. Delete vector embeddings from ChromaDB (with mandatory user_id check)
    delete_personal_doc_vectors(user_id=current_user.id, doc_id=doc.id)

    # 2. Delete physical file from disk
    if os.path.exists(doc.file_path):
        try:
            os.remove(doc.file_path)
        except OSError as e:
            logger.warning(f"Could not remove physical file '{doc.file_path}': {e}")

    # 3. Delete record from database
    db.delete(doc)
    db.commit()
    logger.info(f"Deleted document '{doc.filename}' (id={doc_id}) for user='{current_user.id}'")
    return True


async def upload_common_document(
    file: UploadFile,
    db: Session,
) -> Document:
    """Upload and index a verified placement resource into the common knowledge library."""
    valid_ext, ext = validate_file_extension(file.filename)
    if not valid_ext:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=ext)

    content = await file.read()
    valid_size, size_msg = validate_file_size(len(content))
    if not valid_size:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=size_msg)

    common_dir = os.path.join(settings.UPLOAD_DIR, "common")
    os.makedirs(common_dir, exist_ok=True)
    doc_id = f"common_{uuid.uuid4().hex[:8]}"
    file_path = os.path.join(common_dir, f"{doc_id}_{file.filename}")

    with open(file_path, "wb") as f:
        f.write(content)

    doc = Document(
        id=doc_id,
        user_id=None,
        filename=file.filename,
        file_path=file_path,
        file_size=len(content),
        file_type=ext,
        source_type="common",
        total_pages=1,
        chunk_count=0,
        is_processed=False,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    chunks = extract_and_chunk_file(
        file_path=file_path,
        filename=file.filename,
        doc_id=doc.id,
        user_id="system",
        source_type="common",
    )

    if chunks:
        add_chunks_to_collection(
            collection_name="common_documents",
            ids=[c.chunk_id for c in chunks],
            documents=[c.text for c in chunks],
            metadatas=[c.metadata for c in chunks],
        )

    doc.chunk_count = len(chunks)
    doc.is_processed = True
    db.commit()
    db.refresh(doc)
    return doc
