"""
Translation Routes
Endpoints for chapter translation.
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from src.config.database import get_db
from src.middleware.auth import get_current_user_optional
from src.models.user import User
from src.services.translation_service import translation_service


router = APIRouter(prefix="/chapters", tags=["translation"])


class LanguageInfo(BaseModel):
    """Language information."""
    code: str
    name: str


class LanguagesResponse(BaseModel):
    """Response for available languages."""
    languages: list[LanguageInfo]


class TranslationResponse(BaseModel):
    """Response for translated content."""
    chapter_id: str
    chapter_title: str
    chapter_slug: str
    language: str
    language_name: str
    expertise_level: str
    content: str
    cached: bool


class DirectTranslationRequest(BaseModel):
    """Request for direct text translation."""
    content: str
    language: str


class DirectTranslationResponse(BaseModel):
    """Response for direct translation."""
    language: str
    language_name: str
    content: str


@router.get("/languages", response_model=LanguagesResponse)
async def get_available_languages() -> LanguagesResponse:
    """
    Get list of supported translation languages.

    Returns:
        List of available languages with codes and names
    """
    languages = await translation_service.get_available_languages()
    return LanguagesResponse(
        languages=[LanguageInfo(**lang) for lang in languages]
    )


@router.get("/{slug}/translate", response_model=TranslationResponse)
async def get_chapter_translation(
    slug: str,
    language: str = Query("ur", description="Target language code (default: ur for Urdu)"),
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
) -> TranslationResponse:
    """
    Get translated chapter content.

    Translations are cached for fast retrieval. First request for a new
    translation may take longer while the translation is generated.

    Args:
        slug: Chapter URL slug
        language: Target language code (default: 'ur' for Urdu)
        db: Database session
        current_user: Optional authenticated user

    Returns:
        Translated chapter content

    Raises:
        HTTPException 404: If chapter not found
        HTTPException 400: If language not supported
    """
    # Validate language
    supported = await translation_service.get_available_languages()
    supported_codes = [lang["code"] for lang in supported]

    if language not in supported_codes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Language '{language}' not supported. Supported: {', '.join(supported_codes)}",
        )

    # Get expertise level from user or default
    expertise_level = "beginner"
    if current_user and current_user.expertise_level:
        expertise_level = current_user.expertise_level.value

    # Get translation
    result = await translation_service.translate_chapter(
        db=db,
        slug=slug,
        language=language,
        expertise_level=expertise_level,
    )

    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Chapter '{slug}' not found",
        )

    return TranslationResponse(**result)


@router.post("/translate", response_model=DirectTranslationResponse)
async def translate_content(
    request: DirectTranslationRequest,
) -> DirectTranslationResponse:
    """
    Translate arbitrary content directly.

    This endpoint translates the provided content without requiring
    a chapter to exist in the database.

    Args:
        request: Translation request with content and target language

    Returns:
        Translated content

    Raises:
        HTTPException 400: If language not supported
    """
    # Validate language
    supported = await translation_service.get_available_languages()
    supported_codes = [lang["code"] for lang in supported]

    if request.language not in supported_codes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Language '{request.language}' not supported. Supported: {', '.join(supported_codes)}",
        )

    # Get language name
    language_name = next(
        (lang["name"] for lang in supported if lang["code"] == request.language),
        request.language
    )

    # Translate the content
    translated = await translation_service._translate_text(request.content, request.language)

    return DirectTranslationResponse(
        language=request.language,
        language_name=language_name,
        content=translated,
    )
