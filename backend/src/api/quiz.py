"""
Quiz Routes
Endpoints for quiz retrieval, submission, and attempt history.
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from src.config.database import get_db
from src.middleware.auth import get_current_user, get_current_user_optional
from src.models.user import User
from src.services.quiz_service import quiz_service


router = APIRouter(prefix="/quiz", tags=["quiz"])


# --- Request/Response Models ---

class QuestionResponse(BaseModel):
    """Question for quiz taking (no correct answer)."""
    id: str
    order: int
    question_text: str
    options: list[str]


class QuizResponse(BaseModel):
    """Quiz response for taking the quiz."""
    id: str
    chapter_id: str
    title: str
    description: Optional[str] = None
    question_count: int
    passing_score: int
    questions: list[QuestionResponse]


class QuizSubmitRequest(BaseModel):
    """Request body for quiz submission."""
    answers: dict[str, int]  # question_id -> selected option index
    time_taken: Optional[int] = None  # seconds


class QuestionResultResponse(BaseModel):
    """Question result with correct answer and explanation."""
    question_id: str
    question_text: str
    options: list[str]
    correct_answer: int
    user_answer: Optional[int] = None
    is_correct: bool
    explanation: Optional[str] = None


class QuizResultResponse(BaseModel):
    """Result after quiz submission."""
    attempt_id: str
    quiz_id: str
    quiz_title: str
    score: int
    total_questions: int
    percentage: float
    passed: bool
    passing_score: int
    time_taken: Optional[int] = None
    questions: list[QuestionResultResponse]
    created_at: str


class AttemptSummary(BaseModel):
    """Summary of a quiz attempt."""
    id: str
    quiz_id: str
    quiz_title: Optional[str] = None
    score: int
    total_questions: int
    percentage: float
    passed: bool
    time_taken: Optional[int] = None
    created_at: str


class AttemptsListResponse(BaseModel):
    """Response for list of attempts."""
    attempts: list[AttemptSummary]
    total: int


# --- Endpoints ---

@router.get("/chapter/{chapter_slug}", response_model=QuizResponse)
async def get_chapter_quiz(
    chapter_slug: str,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
) -> QuizResponse:
    """
    Get quiz for a chapter.

    Returns quiz questions without correct answers for quiz taking.

    Args:
        chapter_slug: Chapter URL slug
        db: Database session
        current_user: Authenticated user (optional)

    Returns:
        Quiz with questions

    Raises:
        HTTPException 404: If chapter or quiz not found
    """
    quiz = await quiz_service.get_quiz_by_chapter_slug(
        db=db,
        chapter_slug=chapter_slug,
    )

    if not quiz:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Quiz not found for chapter '{chapter_slug}'",
        )

    return QuizResponse(**quiz)


@router.post("/chapter/{chapter_slug}/submit", response_model=QuizResultResponse)
async def submit_chapter_quiz(
    chapter_slug: str,
    request: QuizSubmitRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> QuizResultResponse:
    """
    Submit quiz answers and get results.

    Requires authentication to track user progress.

    Args:
        chapter_slug: Chapter URL slug
        request: Quiz answers
        db: Database session
        current_user: Authenticated user

    Returns:
        Quiz result with score and feedback

    Raises:
        HTTPException 404: If quiz not found
        HTTPException 401: If not authenticated
    """
    # Get quiz to get its ID
    quiz = await quiz_service.get_quiz_by_chapter_slug(
        db=db,
        chapter_slug=chapter_slug,
    )

    if not quiz:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Quiz not found for chapter '{chapter_slug}'",
        )

    try:
        result = await quiz_service.submit_quiz(
            db=db,
            user_id=current_user.id,
            quiz_id=quiz["id"],
            answers=request.answers,
            time_taken=request.time_taken,
        )
        return QuizResultResponse(**result)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get("/attempts", response_model=AttemptsListResponse)
async def get_user_attempts(
    quiz_id: Optional[str] = None,
    limit: int = 10,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> AttemptsListResponse:
    """
    Get authenticated user's quiz attempts.

    Args:
        quiz_id: Optional quiz ID to filter by
        limit: Maximum attempts to return
        db: Database session
        current_user: Authenticated user

    Returns:
        List of quiz attempts
    """
    attempts = await quiz_service.get_user_attempts(
        db=db,
        user_id=current_user.id,
        quiz_id=quiz_id,
        limit=limit,
    )

    return AttemptsListResponse(
        attempts=[AttemptSummary(**a) for a in attempts],
        total=len(attempts),
    )


@router.get("/attempts/{attempt_id}", response_model=QuizResultResponse)
async def get_attempt_detail(
    attempt_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> QuizResultResponse:
    """
    Get detailed results for a specific quiz attempt.

    Args:
        attempt_id: Attempt UUID
        db: Database session
        current_user: Authenticated user

    Returns:
        Full attempt details with questions and answers

    Raises:
        HTTPException 404: If attempt not found or not owned by user
    """
    attempt = await quiz_service.get_attempt_by_id(
        db=db,
        attempt_id=attempt_id,
        user_id=current_user.id,
    )

    if not attempt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quiz attempt not found",
        )

    return QuizResultResponse(**attempt)
