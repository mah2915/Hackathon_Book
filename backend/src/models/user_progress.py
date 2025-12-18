"""
User Progress Model
Tracks reading progress for each user-chapter combination.
"""

from datetime import datetime
from typing import Optional
from uuid import uuid4

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, func, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.config.database import Base


class UserProgress(Base):
    """
    Track user reading progress per chapter.

    Attributes:
        id: Unique identifier (UUID)
        user_id: Reference to user
        chapter_id: Reference to chapter
        completed: Whether chapter is marked complete
        last_position: Scroll position (percentage 0-100)
        time_spent: Total seconds spent reading
        first_accessed: When user first opened chapter
        last_accessed: Most recent access timestamp
    """

    __tablename__ = "user_progress"
    __table_args__ = (
        UniqueConstraint("user_id", "chapter_id", name="uq_user_chapter_progress"),
    )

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
    chapter_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("chapters.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    completed: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )
    last_position: Mapped[float] = mapped_column(
        Float,
        default=0.0,
        nullable=False,
    )
    time_spent: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )
    first_accessed: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    last_accessed: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    def __repr__(self) -> str:
        status = "completed" if self.completed else f"{self.last_position:.0f}%"
        return f"<UserProgress user={self.user_id[:8]} chapter={self.chapter_id[:8]} {status}>"
