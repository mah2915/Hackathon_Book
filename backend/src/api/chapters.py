"""
Chapter Routes
Endpoints for chapter listing and retrieval.
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from src.config.database import get_db
from src.middleware.auth import get_current_user_optional
from src.models.user import User
from src.services.chapter_service import chapter_service
from src.services.quiz_service import quiz_service


router = APIRouter(prefix="/chapters", tags=["chapters"])


class ChapterSummary(BaseModel):
    """Chapter summary for list view."""
    id: str
    order: int
    title: str
    slug: str
    summary: Optional[str] = None
    estimated_read_time: Optional[int] = None


class ChapterDetail(BaseModel):
    """Full chapter detail with content."""
    id: str
    order: int
    title: str
    slug: str
    content: str
    summary: Optional[str] = None
    estimated_read_time: Optional[int] = None
    expertise_level: str


class ChapterNavigation(BaseModel):
    """Navigation info for previous/next chapters."""
    slug: str
    title: str


class ChapterResponse(BaseModel):
    """Full chapter response with navigation."""
    chapter: ChapterDetail
    navigation: dict


class ChaptersListResponse(BaseModel):
    """Response for chapter list."""
    chapters: list[ChapterSummary]
    total: int


@router.get("", response_model=ChaptersListResponse)
async def list_chapters(
    db: AsyncSession = Depends(get_db),
) -> ChaptersListResponse:
    """
    Get all chapters in order.

    Returns chapter summaries without full content for efficient listing.
    """
    chapters = await chapter_service.list_chapters(db, include_content=False)

    return ChaptersListResponse(
        chapters=[ChapterSummary(**ch) for ch in chapters],
        total=len(chapters),
    )


@router.get("/{slug}", response_model=ChapterResponse)
async def get_chapter(
    slug: str,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
) -> ChapterResponse:
    """
    Get a chapter by slug with personalized content.

    Content is personalized based on user's expertise level if authenticated.
    Anonymous users receive beginner-level content.

    Args:
        slug: Chapter URL slug
        db: Database session
        current_user: Authenticated user (optional)

    Returns:
        Chapter with navigation info

    Raises:
        HTTPException 404: If chapter not found
    """
    # Get expertise level from user or default to beginner
    expertise_level = None
    if current_user:
        expertise_level = current_user.expertise_level

    chapter = await chapter_service.get_chapter_by_slug(
        db=db,
        slug=slug,
        expertise_level=expertise_level,
    )

    if not chapter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Chapter '{slug}' not found",
        )

    # Get navigation
    navigation = await chapter_service.get_adjacent_chapters(
        db=db,
        current_order=chapter["order"],
    )

    return ChapterResponse(
        chapter=ChapterDetail(**chapter),
        navigation=navigation,
    )


class ChapterSummaryResponse(BaseModel):
    """Response for chapter summary endpoint."""
    chapter_id: str
    chapter_slug: str
    chapter_title: str
    summary: Optional[str] = None
    has_quiz: bool = False
    quiz_stats: Optional[dict] = None


@router.get("/{slug}/summary", response_model=ChapterSummaryResponse)
async def get_chapter_summary(
    slug: str,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
) -> ChapterSummaryResponse:
    """
    Get chapter summary with quiz statistics.

    Args:
        slug: Chapter URL slug
        db: Database session
        current_user: Authenticated user (optional)

    Returns:
        Chapter summary with quiz info

    Raises:
        HTTPException 404: If chapter not found
    """
    chapter = await chapter_service.get_chapter_by_slug(db=db, slug=slug)

    if not chapter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Chapter '{slug}' not found",
        )

    # Get quiz stats if user is authenticated
    quiz_stats = None
    has_quiz = False

    if current_user:
        quiz_stats = await quiz_service.get_chapter_quiz_stats(
            db=db,
            user_id=current_user.id,
            chapter_slug=slug,
        )
        has_quiz = quiz_stats is not None
    else:
        # Check if quiz exists without stats
        quiz = await quiz_service.get_quiz_by_chapter_slug(db=db, chapter_slug=slug)
        has_quiz = quiz is not None

    return ChapterSummaryResponse(
        chapter_id=chapter["id"],
        chapter_slug=slug,
        chapter_title=chapter["title"],
        summary=chapter["summary"],
        has_quiz=has_quiz,
        quiz_stats=quiz_stats,
    )
