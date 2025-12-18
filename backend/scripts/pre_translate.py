"""
Translation Pre-generation Script
Pre-generates translations for all chapters to ensure fast response times.
"""

import asyncio
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

from sqlalchemy import select
from src.config.database import async_session_maker, engine, Base
from src.models.chapter import Chapter
from src.services.translation_service import translation_service


# Languages to pre-translate
DEFAULT_LANGUAGES = ["ur"]  # Start with Urdu, add more as needed
ALL_LANGUAGES = ["ur", "hi", "ar", "zh", "es", "fr"]

# Expertise levels to translate
EXPERTISE_LEVELS = ["beginner", "intermediate", "expert"]


async def pre_translate_chapter(
    db,
    chapter: Chapter,
    language: str,
    expertise_level: str,
) -> bool:
    """
    Pre-translate a single chapter/level/language combination.

    Args:
        db: Database session
        chapter: Chapter to translate
        language: Target language code
        expertise_level: Content expertise level

    Returns:
        True if successful, False otherwise
    """
    try:
        source_content = chapter.get_content_for_level(expertise_level)

        await translation_service.get_translation(
            db=db,
            chapter_id=chapter.id,
            language=language,
            expertise_level=expertise_level,
            source_content=source_content,
        )

        return True
    except Exception as e:
        print(f"    Error: {e}")
        return False


async def pre_translate_all(
    languages: list[str] = None,
    expertise_levels: list[str] = None,
    chapter_slugs: list[str] = None,
) -> dict:
    """
    Pre-generate translations for all chapters.

    Args:
        languages: Language codes to translate (default: Urdu only)
        expertise_levels: Expertise levels to translate (default: all)
        chapter_slugs: Specific chapters to translate (default: all)

    Returns:
        Dictionary with translation statistics
    """
    if languages is None:
        languages = DEFAULT_LANGUAGES
    if expertise_levels is None:
        expertise_levels = EXPERTISE_LEVELS

    stats = {
        "total": 0,
        "success": 0,
        "failed": 0,
        "chapters": 0,
    }

    async with async_session_maker() as db:
        # Fetch chapters
        query = select(Chapter).order_by(Chapter.order)
        if chapter_slugs:
            query = query.where(Chapter.slug.in_(chapter_slugs))

        result = await db.execute(query)
        chapters = result.scalars().all()
        stats["chapters"] = len(chapters)

        if not chapters:
            print("No chapters found to translate")
            return stats

        print(f"Found {len(chapters)} chapters to translate")
        print(f"Languages: {', '.join(languages)}")
        print(f"Expertise levels: {', '.join(expertise_levels)}")
        print()

        # Calculate total translations
        total_translations = len(chapters) * len(languages) * len(expertise_levels)
        stats["total"] = total_translations
        print(f"Total translations to generate: {total_translations}")
        print()

        # Process each chapter
        for chapter in chapters:
            print(f"Chapter {chapter.order}: {chapter.title}")

            for language in languages:
                lang_name = translation_service.SUPPORTED_LANGUAGES.get(language, language)

                for level in expertise_levels:
                    print(f"  Translating to {lang_name} ({level})...", end=" ")

                    success = await pre_translate_chapter(
                        db=db,
                        chapter=chapter,
                        language=language,
                        expertise_level=level,
                    )

                    if success:
                        print("OK")
                        stats["success"] += 1
                    else:
                        print("FAILED")
                        stats["failed"] += 1

            # Commit after each chapter
            await db.commit()
            print()

    return stats


async def main():
    """Main entry point for pre-translation."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Pre-generate translations for textbook chapters"
    )
    parser.add_argument(
        "--languages",
        nargs="+",
        default=None,
        help=f"Languages to translate (default: ur). Available: {', '.join(ALL_LANGUAGES)}",
    )
    parser.add_argument(
        "--all-languages",
        action="store_true",
        help="Translate to all supported languages",
    )
    parser.add_argument(
        "--levels",
        nargs="+",
        default=None,
        help=f"Expertise levels to translate (default: all). Available: {', '.join(EXPERTISE_LEVELS)}",
    )
    parser.add_argument(
        "--chapters",
        nargs="+",
        default=None,
        help="Specific chapter slugs to translate (default: all)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be translated without actually translating",
    )

    args = parser.parse_args()

    print("=" * 60)
    print("Translation Pre-generation Script")
    print("=" * 60)
    print()

    # Determine languages
    languages = args.languages
    if args.all_languages:
        languages = ALL_LANGUAGES
    elif languages is None:
        languages = DEFAULT_LANGUAGES

    # Validate languages
    invalid_langs = [l for l in languages if l not in ALL_LANGUAGES]
    if invalid_langs:
        print(f"Error: Invalid language codes: {', '.join(invalid_langs)}")
        print(f"Available: {', '.join(ALL_LANGUAGES)}")
        sys.exit(1)

    # Validate expertise levels
    levels = args.levels
    if levels:
        invalid_levels = [l for l in levels if l not in EXPERTISE_LEVELS]
        if invalid_levels:
            print(f"Error: Invalid expertise levels: {', '.join(invalid_levels)}")
            print(f"Available: {', '.join(EXPERTISE_LEVELS)}")
            sys.exit(1)

    if args.dry_run:
        print("[DRY RUN MODE - No translations will be generated]")
        print()
        print(f"Would translate to: {', '.join(languages)}")
        print(f"Expertise levels: {', '.join(levels or EXPERTISE_LEVELS)}")
        if args.chapters:
            print(f"Chapters: {', '.join(args.chapters)}")
        else:
            print("Chapters: All")
        print()

        # Count chapters
        async with async_session_maker() as db:
            query = select(Chapter)
            if args.chapters:
                query = query.where(Chapter.slug.in_(args.chapters))
            result = await db.execute(query)
            chapters = result.scalars().all()

            total = len(chapters) * len(languages) * len(levels or EXPERTISE_LEVELS)
            print(f"Total translations that would be generated: {total}")

        sys.exit(0)

    # Run pre-translation
    stats = await pre_translate_all(
        languages=languages,
        expertise_levels=levels,
        chapter_slugs=args.chapters,
    )

    print("=" * 60)
    print("Pre-translation Complete!")
    print("=" * 60)
    print()
    print(f"Chapters processed: {stats['chapters']}")
    print(f"Total translations: {stats['total']}")
    print(f"Successful: {stats['success']}")
    print(f"Failed: {stats['failed']}")

    if stats['failed'] > 0:
        print()
        print("Some translations failed. Check the output above for details.")
        sys.exit(1)
    else:
        print()
        print("All translations generated successfully!")
        sys.exit(0)


if __name__ == "__main__":
    asyncio.run(main())
