"""
Progress Service
Business logic for tracking user reading progress.
"""

from typing import Optional

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.user_progress import UserProgress
from src.models.chapter import Chapter


class ProgressService:
    """Service for user progress operations."""

    async def get_user_progress(
        self,
        db: AsyncSession,
        user_id: str,
    ) -> list[dict]:
        """
        Get all progress records for a user.

        Args:
            db: Database session
            user_id: User UUID

        Returns:
            List of progress records with chapter info
        """
        query = (
            select(UserProgress, Chapter)
            .join(Chapter, UserProgress.chapter_id == Chapter.id)
            .where(UserProgress.user_id == user_id)
            .order_by(Chapter.order)
        )
        result = await db.execute(query)
        rows = result.all()

        return [
            {
                "chapter_id": progress.chapter_id,
                "chapter_slug": chapter.slug,
                "chapter_title": chapter.title,
                "chapter_order": chapter.order,
                "completed": progress.completed,
                "last_position": progress.last_position,
                "time_spent": progress.time_spent,
                "last_accessed": progress.last_accessed.isoformat(),
            }
            for progress, chapter in rows
        ]

    async def get_chapter_progress(
        self,
        db: AsyncSession,
        user_id: str,
        chapter_id: str,
    ) -> Optional[dict]:
        """
        Get progress for a specific chapter.

        Args:
            db: Database session
            user_id: User UUID
            chapter_id: Chapter UUID

        Returns:
            Progress dictionary or None
        """
        query = select(UserProgress).where(
            UserProgress.user_id == user_id,
            UserProgress.chapter_id == chapter_id,
        )
        result = await db.execute(query)
        progress = result.scalar_one_or_none()

        if not progress:
            return None

        return {
            "chapter_id": progress.chapter_id,
            "completed": progress.completed,
            "last_position": progress.last_position,
            "time_spent": progress.time_spent,
            "first_accessed": progress.first_accessed.isoformat(),
            "last_accessed": progress.last_accessed.isoformat(),
        }

    async def update_progress(
        self,
        db: AsyncSession,
        user_id: str,
        chapter_id: str,
        completed: Optional[bool] = None,
        last_position: Optional[float] = None,
        time_spent_delta: Optional[int] = None,
    ) -> dict:
        """
        Update or create progress for a chapter.

        Args:
            db: Database session
            user_id: User UUID
            chapter_id: Chapter UUID
            completed: Mark as completed
            last_position: Scroll position (0-100)
            time_spent_delta: Additional seconds to add

        Returns:
            Updated progress dictionary
        """
        # Find existing progress or create new
        query = select(UserProgress).where(
            UserProgress.user_id == user_id,
            UserProgress.chapter_id == chapter_id,
        )
        result = await db.execute(query)
        progress = result.scalar_one_or_none()

        if not progress:
            # Create new progress record
            progress = UserProgress(
                user_id=user_id,
                chapter_id=chapter_id,
                completed=completed or False,
                last_position=last_position or 0.0,
                time_spent=time_spent_delta or 0,
            )
            db.add(progress)
        else:
            # Update existing record
            if completed is not None:
                progress.completed = completed
            if last_position is not None:
                progress.last_position = last_position
            if time_spent_delta is not None:
                progress.time_spent += time_spent_delta

        await db.commit()
        await db.refresh(progress)

        return {
            "chapter_id": progress.chapter_id,
            "completed": progress.completed,
            "last_position": progress.last_position,
            "time_spent": progress.time_spent,
            "first_accessed": progress.first_accessed.isoformat(),
            "last_accessed": progress.last_accessed.isoformat(),
        }

    async def get_overall_progress(
        self,
        db: AsyncSession,
        user_id: str,
    ) -> dict:
        """
        Get overall reading progress statistics.

        Args:
            db: Database session
            user_id: User UUID

        Returns:
            Overall progress statistics
        """
        # Count total chapters
        total_query = select(func.count(Chapter.id))
        total_result = await db.execute(total_query)
        total_chapters = total_result.scalar() or 0

        # Count completed chapters
        completed_query = select(func.count(UserProgress.id)).where(
            UserProgress.user_id == user_id,
            UserProgress.completed == True,
        )
        completed_result = await db.execute(completed_query)
        completed_chapters = completed_result.scalar() or 0

        # Sum total time spent
        time_query = select(func.sum(UserProgress.time_spent)).where(
            UserProgress.user_id == user_id,
        )
        time_result = await db.execute(time_query)
        total_time = time_result.scalar() or 0

        # Count chapters started (any progress)
        started_query = select(func.count(UserProgress.id)).where(
            UserProgress.user_id == user_id,
        )
        started_result = await db.execute(started_query)
        chapters_started = started_result.scalar() or 0

        completion_percentage = (
            (completed_chapters / total_chapters * 100) if total_chapters > 0 else 0
        )

        return {
            "total_chapters": total_chapters,
            "chapters_completed": completed_chapters,
            "chapters_started": chapters_started,
            "completion_percentage": round(completion_percentage, 1),
            "total_time_spent": total_time,
        }

    async def mark_chapter_complete(
        self,
        db: AsyncSession,
        user_id: str,
        chapter_id: str,
    ) -> dict:
        """
        Mark a chapter as completed.

        Args:
            db: Database session
            user_id: User UUID
            chapter_id: Chapter UUID

        Returns:
            Updated progress dictionary
        """
        return await self.update_progress(
            db=db,
            user_id=user_id,
            chapter_id=chapter_id,
            completed=True,
            last_position=100.0,
        )


# Global service instance
progress_service = ProgressService()
