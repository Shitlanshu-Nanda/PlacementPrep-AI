"""SQLAlchemy database metadata and model registration.

Imports all models and the declarative Base class so that Base.metadata
has all entity definitions registered for schema creation and migrations.
"""

from app.db.base_class import Base  # noqa: F401
from app.models.user import User  # noqa: F401
from app.models.document import Document  # noqa: F401
from app.models.chat import ChatSession, ChatMessage  # noqa: F401

__all__ = ["Base", "User", "Document", "ChatSession", "ChatMessage"]
