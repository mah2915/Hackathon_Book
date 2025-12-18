"""
Translation Service
Handles chapter translation with caching for fast retrieval.
"""

import hashlib
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.config.settings import settings
from src.models.chapter import Chapter
from src.models.translation import Translation


class TranslationService:
    """
    Service for translating chapter content with caching.

    Supports multiple translation backends:
    1. Google Cloud Translation API (if API key configured)
    2. googletrans library (free, rate-limited fallback)

    Translations are cached in the database to ensure:
    - Fast response times (<3s target)
    - Reduced API costs
    - Offline availability for cached content
    """

    SUPPORTED_LANGUAGES = {
        "ur": "Urdu",
        "hi": "Hindi",
        "ar": "Arabic",
        "zh": "Chinese",
        "es": "Spanish",
        "fr": "French",
    }

    DEFAULT_LANGUAGE = "ur"  # Urdu as primary target

    def __init__(self):
        """Initialize the translation service."""
        self._translator = None

    def _get_content_hash(self, content: str) -> str:
        """
        Generate a hash of content for cache invalidation.

        Args:
            content: Source content

        Returns:
            SHA-256 hash string
        """
        return hashlib.sha256(content.encode('utf-8')).hexdigest()

    async def _translate_text(self, text: str, target_language: str) -> str:
        """
        Translate text using available translation backend.

        Args:
            text: Source text in English
            target_language: Target language code

        Returns:
            Translated text
        """
        # Try Google Cloud Translation API first if configured
        if settings.google_translate_api_key:
            return await self._translate_with_google_cloud(text, target_language)

        # Fall back to googletrans library
        return await self._translate_with_googletrans(text, target_language)

    async def _translate_with_google_cloud(self, text: str, target_language: str) -> str:
        """
        Translate using Google Cloud Translation API.

        Args:
            text: Source text
            target_language: Target language code

        Returns:
            Translated text
        """
        try:
            from google.cloud import translate_v2 as translate

            client = translate.Client()
            result = client.translate(text, target_language=target_language)
            return result['translatedText']
        except ImportError:
            # google-cloud-translate not installed, use fallback
            return await self._translate_with_googletrans(text, target_language)
        except Exception as e:
            print(f"Google Cloud Translation error: {e}")
            return await self._translate_with_googletrans(text, target_language)

    async def _translate_with_googletrans(self, text: str, target_language: str) -> str:
        """
        Translate using deep-translator library (free alternative).

        Args:
            text: Source text
            target_language: Target language code

        Returns:
            Translated text
        """
        try:
            from deep_translator import GoogleTranslator

            # deep-translator has a 5000 char limit per request
            max_chunk_size = 4500

            if len(text) <= max_chunk_size:
                translator = GoogleTranslator(source='en', target=target_language)
                return translator.translate(text)

            # Chunk large texts by paragraphs
            paragraphs = text.split('\n\n')
            translated_parts = []
            current_chunk = ""

            for para in paragraphs:
                if len(current_chunk) + len(para) + 2 <= max_chunk_size:
                    current_chunk += para + "\n\n"
                else:
                    if current_chunk:
                        translator = GoogleTranslator(source='en', target=target_language)
                        translated_parts.append(translator.translate(current_chunk.strip()))
                    current_chunk = para + "\n\n"

            # Translate remaining chunk
            if current_chunk:
                translator = GoogleTranslator(source='en', target=target_language)
                translated_parts.append(translator.translate(current_chunk.strip()))

            return "\n\n".join(translated_parts)

        except Exception as e:
            print(f"deep-translator error: {e}")
            # Return original text with error notice if translation fails
            return f"[Translation unavailable]\n\n{text}"

    async def get_translation(
        self,
        db: AsyncSession,
        chapter_id: str,
        language: str,
        expertise_level: str,
        source_content: str,
    ) -> Optional[Translation]:
        """
        Get cached translation or create new one.

        Args:
            db: Database session
            chapter_id: Chapter UUID
            language: Target language code
            expertise_level: Content expertise level
            source_content: Source content to translate

        Returns:
            Translation object
        """
        content_hash = self._get_content_hash(source_content)

        # Check for existing translation
        query = select(Translation).where(
            Translation.chapter_id == chapter_id,
            Translation.language == language,
            Translation.expertise_level == expertise_level,
        )
        result = await db.execute(query)
        translation = result.scalar_one_or_none()

        if translation:
            # Check if source content has changed
            if translation.content_hash == content_hash:
                return translation
            # Content changed, need to re-translate
            translated_content = await self._translate_text(source_content, language)
            translation.translated_content = translated_content
            translation.content_hash = content_hash
            await db.flush()
            return translation

        # Create new translation
        translated_content = await self._translate_text(source_content, language)

        translation = Translation(
            chapter_id=chapter_id,
            language=language,
            expertise_level=expertise_level,
            content_hash=content_hash,
            translated_content=translated_content,
        )
        db.add(translation)
        await db.flush()

        return translation

    async def translate_chapter(
        self,
        db: AsyncSession,
        slug: str,
        language: str = DEFAULT_LANGUAGE,
        expertise_level: str = "beginner",
    ) -> Optional[dict]:
        """
        Get translated chapter content.

        Args:
            db: Database session
            slug: Chapter URL slug
            language: Target language code
            expertise_level: Content expertise level

        Returns:
            Dictionary with translated content or None if chapter not found
        """
        # Get chapter
        query = select(Chapter).where(Chapter.slug == slug)
        result = await db.execute(query)
        chapter = result.scalar_one_or_none()

        if not chapter:
            return None

        # Get source content for expertise level
        source_content = chapter.get_content_for_level(expertise_level)

        # Get or create translation
        translation = await self.get_translation(
            db=db,
            chapter_id=chapter.id,
            language=language,
            expertise_level=expertise_level,
            source_content=source_content,
        )

        return {
            "chapter_id": chapter.id,
            "chapter_title": chapter.title,
            "chapter_slug": chapter.slug,
            "language": language,
            "language_name": self.SUPPORTED_LANGUAGES.get(language, language),
            "expertise_level": expertise_level,
            "content": translation.translated_content,
            "cached": True,  # Always cached after first request
        }

    async def get_available_languages(self) -> list[dict]:
        """
        Get list of supported languages.

        Returns:
            List of language dictionaries with code and name
        """
        return [
            {"code": code, "name": name}
            for code, name in self.SUPPORTED_LANGUAGES.items()
        ]

    async def invalidate_cache(
        self,
        db: AsyncSession,
        chapter_id: Optional[str] = None,
        language: Optional[str] = None,
    ) -> int:
        """
        Invalidate cached translations.

        Args:
            db: Database session
            chapter_id: Optional - invalidate for specific chapter
            language: Optional - invalidate for specific language

        Returns:
            Number of cache entries invalidated
        """
        query = select(Translation)

        if chapter_id:
            query = query.where(Translation.chapter_id == chapter_id)
        if language:
            query = query.where(Translation.language == language)

        result = await db.execute(query)
        translations = result.scalars().all()

        count = len(translations)
        for t in translations:
            await db.delete(t)

        return count


# Global service instance
translation_service = TranslationService()
