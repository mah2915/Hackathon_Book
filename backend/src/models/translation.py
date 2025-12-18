"""
Translation Model
Caches translated chapter content for fast retrieval.
"""

from datetime import datetime
from typing import Optional
from uuid import uuid4

from sqlalchemy import DateTime, ForeignKey, String, Text, func, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.config.database import Base


class Translation(Base):
    """
    Translation cache model for storing translated chapter content.

    Translations are cached to avoid repeated API calls and ensure
    fast response times (<3s target).

    Attributes:
        id: Unique identifier (UUID)
        chapter_id: Reference to the source chapter
        language: Target language code (e.g., 'ur' for Urdu)
        expertise_level: Content variant that was translated
        content_hash: Hash of source content to detect changes
        translated_content: The translated text
        created_at: When translation was created
        updated_at: When translation was last updated
    """

    __tablename__ = "translations"

    id: Mapped[str] = mapped_column(
        UUID(as_uuid=False),
        primary_key=True,
        default=lambda: str(uuid4()),
    )
    chapter_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("chapters.id", ondelete="CASCADE"),
        nullable=False,
    )
    language: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
        index=True,
    )
    expertise_level: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )
    content_hash: Mapped[str] = mapped_column(
        String(64),  # SHA-256 hash
        nullable=False,
    )
    translated_content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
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
    chapter = relationship("Chapter", back_populates="translations")

    # Composite index for efficient lookups
    __table_args__ = (
        Index(
            'ix_translation_chapter_lang_level',
            'chapter_id',
            'language',
            'expertise_level',
            unique=True,
        ),
    )

    def __repr__(self) -> str:
        return f"<Translation {self.language} for chapter {self.chapter_id[:8]}...>"

    def to_dict(self) -> dict:
        """Convert to dictionary for API responses."""
        return {
            "id": self.id,
            "chapter_id": self.chapter_id,
            "language": self.language,
            "expertise_level": self.expertise_level,
            "translated_content": self.translated_content,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
