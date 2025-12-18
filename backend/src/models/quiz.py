"""
Quiz Model
Represents a quiz associated with a chapter.
"""

from datetime import datetime
from typing import Optional, TYPE_CHECKING
from uuid import uuid4

from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.config.database import Base

if TYPE_CHECKING:
    from src.models.chapter import Chapter
    from src.models.question import Question
    from src.models.quiz_attempt import QuizAttempt


class Quiz(Base):
    """
    Quiz model for chapter assessments.

    Attributes:
        id: Unique identifier (UUID)
        chapter_id: Associated chapter
        title: Quiz title
        description: Optional quiz description
        question_count: Number of questions
        passing_score: Minimum percentage to pass (0-100)
        created_at: Creation timestamp
        updated_at: Last update timestamp
    """

    __tablename__ = "quizzes"

    id: Mapped[str] = mapped_column(
        UUID(as_uuid=False),
        primary_key=True,
        default=lambda: str(uuid4()),
    )
    chapter_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("chapters.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )
    description: Mapped[Optional[str]] = mapped_column(
        String(500),
        nullable=True,
    )
    question_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=5,
    )
    passing_score: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=70,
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
    chapter: Mapped["Chapter"] = relationship("Chapter", back_populates="quizzes")
    questions: Mapped[list["Question"]] = relationship(
        "Question",
        back_populates="quiz",
        cascade="all, delete-orphan",
        order_by="Question.order",
    )
    attempts: Mapped[list["QuizAttempt"]] = relationship(
        "QuizAttempt",
        back_populates="quiz",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<Quiz {self.title} for chapter {self.chapter_id}>"
