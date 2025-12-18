"""
QuizAttempt Model
Tracks user attempts at quizzes with scores and answers.
"""

from datetime import datetime
from typing import Optional, TYPE_CHECKING
from uuid import uuid4

from sqlalchemy import DateTime, ForeignKey, Integer, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.config.database import Base

if TYPE_CHECKING:
    from src.models.user import User
    from src.models.quiz import Quiz


class QuizAttempt(Base):
    """
    QuizAttempt model for tracking user quiz submissions.

    Attributes:
        id: Unique identifier (UUID)
        user_id: User who took the quiz
        quiz_id: Quiz that was attempted
        score: Number of correct answers
        total_questions: Total number of questions
        answers: JSON object mapping question_id to selected answer index
        passed: Whether the user passed the quiz
        time_taken: Time taken in seconds
        created_at: When the attempt was submitted
    """

    __tablename__ = "quiz_attempts"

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
    quiz_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("quizzes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    score: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
    total_questions: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
    answers: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
    )
    passed: Mapped[bool] = mapped_column(
        nullable=False,
        default=False,
    )
    time_taken: Mapped[Optional[int]] = mapped_column(
        Integer,
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="quiz_attempts")
    quiz: Mapped["Quiz"] = relationship("Quiz", back_populates="attempts")

    def __repr__(self) -> str:
        return f"<QuizAttempt {self.score}/{self.total_questions} by user {self.user_id}>"

    @property
    def percentage(self) -> float:
        """Calculate the percentage score."""
        if self.total_questions == 0:
            return 0.0
        return (self.score / self.total_questions) * 100
