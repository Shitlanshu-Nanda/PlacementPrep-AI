"""Document management Pydantic schemas."""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict


class DocumentResponse(BaseModel):
    """Document record representation."""
    id: str
    user_id: Optional[str] = None
    filename: str
    file_size: int
    file_type: str
    source_type: str
    total_pages: int
    chunk_count: int
    is_processed: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DocumentListResponse(BaseModel):
    """List response for documents."""
    total: int
    items: List[DocumentResponse]
