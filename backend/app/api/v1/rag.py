"""Dual-Knowledge RAG API endpoints supporting student notes and common placement knowledge."""

import json
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.chat import ChatMessage, ChatSession
from app.models.user import User
from app.rag.generator import generate_rag_answer
from app.rag.retriever import DualKnowledgeRetriever
from app.schemas.rag import (
    ChatMessageResponse,
    ChatQueryRequest,
    ChatQueryResponse,
    ChatSessionCreate,
    ChatSessionResponse,
    Citation,
)

router = APIRouter()


@router.get("/status")
def rag_status():
    """Module health check."""
    return {"module": "rag", "ready": True}


@router.post("/sessions", response_model=ChatSessionResponse, status_code=status.HTTP_201_CREATED)
def create_session(
    session_in: ChatSessionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new conversational RAG session."""
    session = ChatSession(
        user_id=current_user.id,
        title=session_in.title or "New Conversation",
        source_mode=session_in.source_mode,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return ChatSessionResponse.model_validate(session)


@router.get("/sessions", response_model=List[ChatSessionResponse])
def list_sessions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List conversational sessions belonging to the authenticated student."""
    sessions = (
        db.query(ChatSession)
        .filter(ChatSession.user_id == current_user.id)
        .order_by(ChatSession.updated_at.desc())
        .all()
    )
    return [ChatSessionResponse.model_validate(s) for s in sessions]


@router.get("/sessions/{session_id}/messages", response_model=List[ChatMessageResponse])
def get_session_messages(
    session_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve message history with citation metadata for a session."""
    session = (
        db.query(ChatSession)
        .filter(ChatSession.id == session_id, ChatSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Chat session '{session_id}' not found.",
        )

    messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session.id)
        .order_by(ChatMessage.created_at.asc())
        .all()
    )

    result: List[ChatMessageResponse] = []
    for msg in messages:
        cits = None
        if msg.citations:
            try:
                raw_cits = json.loads(msg.citations)
                cits = [Citation(**c) for c in raw_cits]
            except Exception:
                cits = None
        result.append(
            ChatMessageResponse(
                id=msg.id,
                role=msg.role,
                content=msg.content,
                citations=cits,
                source_mode=msg.source_mode,
                created_at=msg.created_at,
            )
        )
    return result


@router.post("/chat", response_model=ChatQueryResponse)
def chat_query(
    query_in: ChatQueryRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Execute a Dual-Knowledge RAG query with explicit source_mode routing:
    - 'my_docs': Retrieves strictly from student's personal notes (enforcing user_id boundary).
    - 'placement_lib': Retrieves from verified common placement knowledge (DSA, OS, DBMS, CN, HR).
    - 'both': Combines context from personal and common collections with distinct origin tags.
    Returns grounded citations without hallucination.
    """
    # 1. Resolve or create chat session
    session = None
    if query_in.session_id:
        session = (
            db.query(ChatSession)
            .filter(ChatSession.id == query_in.session_id, ChatSession.user_id == current_user.id)
            .first()
        )
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Chat session '{query_in.session_id}' not found.",
            )
    else:
        session = ChatSession(
            user_id=current_user.id,
            title=query_in.query[:45].strip(),
            source_mode=query_in.source_mode,
        )
        db.add(session)
        db.commit()
        db.refresh(session)

    # 2. Dual-Knowledge Retrieval
    retriever = DualKnowledgeRetriever()
    items, citations, context_text = retriever.retrieve(
        query=query_in.query,
        user_id=current_user.id,
        source_mode=query_in.source_mode,
        top_k=query_in.top_k,
    )

    # 3. Grounded Answer Synthesis
    answer = generate_rag_answer(
        query=query_in.query,
        retrieved_items=items,
        citations=citations,
        context_text=context_text,
        source_mode=query_in.source_mode,
    )

    # 4. Persist conversation turns
    user_msg = ChatMessage(
        session_id=session.id,
        role="user",
        content=query_in.query,
        source_mode=query_in.source_mode,
    )
    db.add(user_msg)

    serialized_citations = (
        json.dumps([c.model_dump() for c in citations]) if citations else None
    )
    bot_msg = ChatMessage(
        session_id=session.id,
        role="assistant",
        content=answer,
        citations=serialized_citations,
        source_mode=query_in.source_mode,
    )
    db.add(bot_msg)

    session.source_mode = query_in.source_mode
    db.commit()

    return ChatQueryResponse(
        answer=answer,
        session_id=session.id,
        source_mode=query_in.source_mode,
        citations=citations,
    )
