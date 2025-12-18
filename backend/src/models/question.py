"""
Question Model
Represents a quiz question with multiple choice options.
"""

from datetime import datetime
from typing import Optional, TYPE_CHECKING
from uuid import uuid4

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.config.database import Base

if TYPE_CHECKING:
    from src.models.quiz import Quiz


class Question(Base):
    """
    Question model for quiz questions.

    Attributes:
        id: Unique identifier (UUID)
        quiz_id: Associated quiz
        order: Question order within quiz
        question_text: The question text
        options: JSON array of answer options
        correct_answer: Index of the correct option (0-based)
        explanation: Explanation of the correct answer
        created_at: Creation timestamp
    """

    __tablename__ = "questions"

    id: Mapped[str] = mapped_column(
        UUID(as_uuid=False),
        primary_key=True,
        default=lambda: str(uuid4()),
    )
    quiz_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("quizzes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    order: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
    )
    question_text: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    options: Mapped[list] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
    )
    correct_answer: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
    explanation: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # Relationships
    quiz: Mapped["Quiz"] = relationship("Quiz", back_populates="questions")

    def __repr__(self) -> str:
        return f"<Question {self.order} for quiz {self.quiz_id}>"

    def is_correct(self, answer_index: int) -> bool:
        """Check if the given answer is correct."""
        return answer_index == self.correct_answer
