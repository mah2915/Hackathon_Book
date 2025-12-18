"""
Progress Routes
Endpoints for tracking user reading progress.
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from src.config.database import get_db
from src.middleware.auth import get_current_user
from src.models.user import User
from src.services.chapter_service import chapter_service
from src.services.progress_service import progress_service


router = APIRouter(prefix="/progress", tags=["progress"])


class ChapterProgressResponse(BaseModel):
    """Progress for a single chapter."""
    chapter_id: str
    chapter_slug: str
    chapter_title: str
    chapter_order: int
    completed: bool
    last_position: float
    time_spent: int
    last_accessed: str


class OverallProgressResponse(BaseModel):
    """Overall reading progress statistics."""
    total_chapters: int
    chapters_completed: int
    chapters_started: int
    completion_percentage: float
    total_time_spent: int


class ProgressListResponse(BaseModel):
    """Response for all user progress."""
    progress: list[ChapterProgressResponse]
    overall: OverallProgressResponse


class UpdateProgressRequest(BaseModel):
    """Request to update reading progress."""
    completed: Optional[bool] = None
    last_position: Optional[float] = Field(None, ge=0, le=100)
    time_spent_delta: Optional[int] = Field(None, ge=0)


class ProgressUpdateResponse(BaseModel):
    """Response after updating progress."""
    chapter_id: str
    completed: bool
    last_position: float
    time_spent: int
    first_accessed: str
    last_accessed: str


@router.get("", response_model=ProgressListResponse)
async def get_all_progress(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ProgressListResponse:
    """
    Get all reading progress for current user.

    Returns progress for all chapters the user has started,
    along with overall completion statistics.
    """
    progress = await progress_service.get_user_progress(
        db=db,
        user_id=current_user.id,
    )

    overall = await progress_service.get_overall_progress(
        db=db,
        user_id=current_user.id,
    )

    return ProgressListResponse(
        progress=[ChapterProgressResponse(**p) for p in progress],
        overall=OverallProgressResponse(**overall),
    )


@router.get("/overall", response_model=OverallProgressResponse)
async def get_overall_progress(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> OverallProgressResponse:
    """
    Get overall reading progress statistics.

    Returns completion percentage, time spent, and chapter counts.
    """
    overall = await progress_service.get_overall_progress(
        db=db,
        user_id=current_user.id,
    )

    return OverallProgressResponse(**overall)


@router.post("/{chapter_slug}", response_model=ProgressUpdateResponse)
async def update_chapter_progress(
    chapter_slug: str,
    request: UpdateProgressRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ProgressUpdateResponse:
    """
    Update reading progress for a chapter.

    Args:
        chapter_slug: Chapter URL slug
        request: Progress update data
        db: Database session
        current_user: Authenticated user

    Returns:
        Updated progress record

    Raises:
        HTTPException 404: If chapter not found
    """
    # Get chapter by slug to get ID
    chapter = await chapter_service.get_chapter_by_slug(
        db=db,
        slug=chapter_slug,
    )

    if not chapter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Chapter '{chapter_slug}' not found",
        )

    progress = await progress_service.update_progress(
        db=db,
        user_id=current_user.id,
        chapter_id=chapter["id"],
        completed=request.completed,
        last_position=request.last_position,
        time_spent_delta=request.time_spent_delta,
    )

    return ProgressUpdateResponse(**progress)


@router.post("/{chapter_slug}/complete", response_model=ProgressUpdateResponse)
async def mark_chapter_complete(
    chapter_slug: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ProgressUpdateResponse:
    """
    Mark a chapter as completed.

    Convenience endpoint that sets completed=True and position=100%.

    Args:
        chapter_slug: Chapter URL slug
        db: Database session
        current_user: Authenticated user

    Returns:
        Updated progress record

    Raises:
        HTTPException 404: If chapter not found
    """
    # Get chapter by slug to get ID
    chapter = await chapter_service.get_chapter_by_slug(
        db=db,
        slug=chapter_slug,
    )

    if not chapter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Chapter '{chapter_slug}' not found",
        )

    progress = await progress_service.mark_chapter_complete(
        db=db,
        user_id=current_user.id,
        chapter_id=chapter["id"],
    )

    return ProgressUpdateResponse(**progress)
