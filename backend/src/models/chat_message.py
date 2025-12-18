"""
ChatMessage Model
Stores chat messages between users and the RAG-powered chatbot.
"""

from datetime import datetime
from typing import Optional
from uuid import uuid4

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.config.database import Base


class ChatMessage(Base):
    """
    Chat message model for storing user queries and bot responses.

    Attributes:
        id: Unique identifier (UUID)
        user_id: Reference to the user who sent the message
        chapter_id: Optional reference to chapter context
        query: User's question
        response: Bot's response
        citations: JSON array of citation objects with chapter_id, chunk_id, text
        is_grounded: Whether response is grounded in textbook content
        similarity_score: Highest similarity score from retrieved chunks
        created_at: Timestamp when message was created
    """

    __tablename__ = "chat_messages"

    id: Mapped[str] = mapped_column(
        UUID(as_uuid=False),
        primary_key=True,
        default=lambda: str(uuid4()),
    )
    user_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    chapter_id: Mapped[Optional[str]] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("chapters.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    query: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    response: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    citations: Mapped[Optional[dict]] = mapped_column(
        JSONB,
        nullable=True,
        default=list,
    )
    is_grounded: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
    )
    similarity_score: Mapped[Optional[float]] = mapped_column(
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # Relationships
    user = relationship("User", back_populates="chat_messages")
    chapter = relationship("Chapter", back_populates="chat_messages")

    def __repr__(self) -> str:
        return f"<ChatMessage {self.id[:8]}... by user {self.user_id[:8]}...>"

    def to_dict(self) -> dict:
        """Convert to dictionary for API responses."""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "chapter_id": self.chapter_id,
            "query": self.query,
            "response": self.response,
            "citations": self.citations or [],
            "is_grounded": self.is_grounded,
            "similarity_score": self.similarity_score,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
