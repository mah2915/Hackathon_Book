"""
Chapter Model
Represents a textbook chapter with content variants for personalization.
"""

from datetime import datetime
from typing import Optional
from uuid import uuid4

from sqlalchemy import DateTime, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.config.database import Base


class Chapter(Base):
    """
    Chapter model for textbook sections.

    Attributes:
        id: Unique identifier (UUID)
        order: Display order (1-8)
        title: Chapter title
        slug: URL-friendly identifier
        content_beginner: Beginner-level content (MDX)
        content_intermediate: Intermediate-level content (MDX)
        content_expert: Expert-level content (MDX)
        summary: Auto-generated summary
        estimated_read_time: Minutes to read
        created_at: Creation timestamp
        updated_at: Last content update timestamp
    """

    __tablename__ = "chapters"

    id: Mapped[str] = mapped_column(
        UUID(as_uuid=False),
        primary_key=True,
        default=lambda: str(uuid4()),
    )
    order: Mapped[int] = mapped_column(
        Integer,
        unique=True,
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )
    slug: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
        index=True,
    )
    content_beginner: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    content_intermediate: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    content_expert: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    summary: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    estimated_read_time: Mapped[Optional[int]] = mapped_column(
        Integer,
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        onupdate=func.now(),
        nullable=True,
    )

    # Relationships
    chat_messages = relationship("ChatMessage", back_populates="chapter")
    translations = relationship("Translation", back_populates="chapter", cascade="all, delete-orphan")
    quizzes = relationship("Quiz", back_populates="chapter", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Chapter {self.order}: {self.title}>"

    def get_content_for_level(self, expertise_level: str) -> str:
        """
        Get content based on user expertise level.

        Args:
            expertise_level: beginner, intermediate, or expert

        Returns:
            Content appropriate for the expertise level
        """
        content_map = {
            "beginner": self.content_beginner,
            "intermediate": self.content_intermediate,
            "expert": self.content_expert,
        }
        return content_map.get(expertise_level, self.content_beginner)
