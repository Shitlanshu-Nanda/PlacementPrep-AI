"""Dual-Knowledge RAG Pydantic schemas."""

from datetime import datetime
from typing import List, Literal, Optional
from pydantic import BaseModel, ConfigDict, Field


class Citation(BaseModel):
    """Grounded document snippet citation."""
    filename: str
    page_or_section: str
    snippet: str
    source_type: Literal["personal", "common"]


class ChatQueryRequest(BaseModel):
    """Payload for conversational RAG queries."""
    query: str = Field(min_length=1, max_length=4000)
    session_id: Optional[str] = None
    source_mode: Literal["my_docs", "placement_lib", "both"] = "both"
    top_k: int = Field(default=4, ge=1, le=10)


class ChatQueryResponse(BaseModel):
    """Response returned from RAG query."""
    answer: str
    session_id: str
    source_mode: str
    citations: List[Citation]


class ChatSessionCreate(BaseModel):
    """Payload for starting a new chat session."""
    title: Optional[str] = "New Conversation"
    source_mode: Literal["my_docs", "placement_lib", "both"] = "both"


class ChatMessageResponse(BaseModel):
    """Single chat message model with citations."""
    id: str
    role: str
    content: str
    citations: Optional[List[Citation]] = None
    source_mode: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ChatSessionResponse(BaseModel):
    """Chat session header and metadata."""
    id: str
    title: str
    source_mode: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
