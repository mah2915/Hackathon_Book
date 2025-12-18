"""
Chapter Service
Business logic for chapter retrieval and content personalization.
"""

from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.chapter import Chapter
from src.models.user import ExpertiseLevel


class ChapterService:
    """Service for chapter operations."""

    async def list_chapters(
        self,
        db: AsyncSession,
        include_content: bool = False,
    ) -> list[dict]:
        """
        List all chapters in order.

        Args:
            db: Database session
            include_content: Whether to include full content (default False for list views)

        Returns:
            List of chapter dictionaries
        """
        query = select(Chapter).order_by(Chapter.order)
        result = await db.execute(query)
        chapters = result.scalars().all()

        chapter_list = []
        for chapter in chapters:
            chapter_dict = {
                "id": chapter.id,
                "order": chapter.order,
                "title": chapter.title,
                "slug": chapter.slug,
                "summary": chapter.summary,
                "estimated_read_time": chapter.estimated_read_time,
            }
            if include_content:
                chapter_dict["content_beginner"] = chapter.content_beginner
                chapter_dict["content_intermediate"] = chapter.content_intermediate
                chapter_dict["content_expert"] = chapter.content_expert
            chapter_list.append(chapter_dict)

        return chapter_list

    async def get_chapter_by_slug(
        self,
        db: AsyncSession,
        slug: str,
        expertise_level: Optional[ExpertiseLevel] = None,
    ) -> Optional[dict]:
        """
        Get a chapter by its slug with personalized content.

        Args:
            db: Database session
            slug: Chapter URL slug
            expertise_level: User's expertise level for content selection

        Returns:
            Chapter dictionary with appropriate content, or None if not found
        """
        query = select(Chapter).where(Chapter.slug == slug)
        result = await db.execute(query)
        chapter = result.scalar_one_or_none()

        if not chapter:
            return None

        # Get content based on expertise level
        level = expertise_level.value if expertise_level else "beginner"
        content = chapter.get_content_for_level(level)

        return {
            "id": chapter.id,
            "order": chapter.order,
            "title": chapter.title,
            "slug": chapter.slug,
            "content": content,
            "summary": chapter.summary,
            "estimated_read_time": chapter.estimated_read_time,
            "expertise_level": level,
        }

    async def get_chapter_by_id(
        self,
        db: AsyncSession,
        chapter_id: str,
    ) -> Optional[Chapter]:
        """
        Get a chapter by its ID.

        Args:
            db: Database session
            chapter_id: Chapter UUID

        Returns:
            Chapter object or None
        """
        query = select(Chapter).where(Chapter.id == chapter_id)
        result = await db.execute(query)
        return result.scalar_one_or_none()

    async def get_adjacent_chapters(
        self,
        db: AsyncSession,
        current_order: int,
    ) -> dict:
        """
        Get previous and next chapters for navigation.

        Args:
            db: Database session
            current_order: Current chapter order number

        Returns:
            Dictionary with 'previous' and 'next' chapter info
        """
        # Get previous chapter
        prev_query = (
            select(Chapter)
            .where(Chapter.order < current_order)
            .order_by(Chapter.order.desc())
            .limit(1)
        )
        prev_result = await db.execute(prev_query)
        prev_chapter = prev_result.scalar_one_or_none()

        # Get next chapter
        next_query = (
            select(Chapter)
            .where(Chapter.order > current_order)
            .order_by(Chapter.order.asc())
            .limit(1)
        )
        next_result = await db.execute(next_query)
        next_chapter = next_result.scalar_one_or_none()

        return {
            "previous": {
                "slug": prev_chapter.slug,
                "title": prev_chapter.title,
            } if prev_chapter else None,
            "next": {
                "slug": next_chapter.slug,
                "title": next_chapter.title,
            } if next_chapter else None,
        }

    async def get_chapter_count(self, db: AsyncSession) -> int:
        """
        Get total number of chapters.

        Args:
            db: Database session

        Returns:
            Chapter count
        """
        query = select(Chapter)
        result = await db.execute(query)
        return len(result.scalars().all())


# Global service instance
chapter_service = ChapterService()
