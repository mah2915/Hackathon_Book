"""
Comprehensive Seed Script
Runs all seeders in the correct order to populate the database.
"""

import asyncio
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

from src.config.database import engine, Base, async_session_maker
from src.config.settings import print_startup_info


async def create_tables():
    """Create all database tables."""
    print("Creating database tables...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Tables created successfully")


async def seed_chapters(clear: bool = False):
    """Seed chapter data."""
    print("\n" + "=" * 40)
    print("Seeding Chapters")
    print("=" * 40)

    from scripts.seed_chapters import seed_chapters as _seed_chapters
    await _seed_chapters(clear_existing=clear)


async def seed_quizzes(clear: bool = False):
    """Seed quiz data."""
    print("\n" + "=" * 40)
    print("Seeding Quizzes")
    print("=" * 40)

    from scripts.seed_quizzes import seed_quizzes as _seed_quizzes
    await _seed_quizzes(clear_existing=clear)


async def index_chapters():
    """Index chapters in Qdrant for RAG."""
    print("\n" + "=" * 40)
    print("Indexing Chapters for RAG")
    print("=" * 40)

    try:
        from rag.indexer.index_chapters import index_all_chapters
        await index_all_chapters()
    except ImportError as e:
        print(f"Skipping RAG indexing: {e}")
    except Exception as e:
        print(f"RAG indexing failed: {e}")
        print("You can run this separately with: python -m rag.indexer.index_chapters")


async def verify_data():
    """Verify seeded data counts."""
    print("\n" + "=" * 40)
    print("Verifying Seeded Data")
    print("=" * 40)

    from sqlalchemy import select, func
    from src.models.chapter import Chapter
    from src.models.quiz import Quiz
    from src.models.question import Question

    async with async_session_maker() as session:
        # Count chapters
        result = await session.execute(select(func.count(Chapter.id)))
        chapter_count = result.scalar()

        # Count quizzes
        result = await session.execute(select(func.count(Quiz.id)))
        quiz_count = result.scalar()

        # Count questions
        result = await session.execute(select(func.count(Question.id)))
        question_count = result.scalar()

    print(f"  Chapters: {chapter_count}")
    print(f"  Quizzes: {quiz_count}")
    print(f"  Questions: {question_count}")

    return {
        "chapters": chapter_count,
        "quizzes": quiz_count,
        "questions": question_count,
    }


async def main():
    """Main entry point for comprehensive seeding."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Seed all data into the database"
    )
    parser.add_argument(
        "--clear",
        action="store_true",
        help="Clear existing data before seeding",
    )
    parser.add_argument(
        "--skip-chapters",
        action="store_true",
        help="Skip chapter seeding",
    )
    parser.add_argument(
        "--skip-quizzes",
        action="store_true",
        help="Skip quiz seeding",
    )
    parser.add_argument(
        "--skip-rag",
        action="store_true",
        help="Skip RAG indexing",
    )
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="Only verify existing data, don't seed",
    )

    args = parser.parse_args()

    print("=" * 60)
    print("AI-Native Textbook - Comprehensive Seed Script")
    print("=" * 60)

    # Print configuration info
    print_startup_info()

    if args.verify_only:
        await verify_data()
        return

    # Create tables
    await create_tables()

    # Seed in order
    if not args.skip_chapters:
        await seed_chapters(clear=args.clear)

    if not args.skip_quizzes:
        await seed_quizzes(clear=args.clear)

    if not args.skip_rag:
        await index_chapters()

    # Verify
    counts = await verify_data()

    print("\n" + "=" * 60)
    print("Seeding Complete!")
    print("=" * 60)

    if counts["chapters"] == 0:
        print("\nWARNING: No chapters found. Check for errors above.")
        sys.exit(1)

    print("\nNext steps:")
    print("  1. Start the backend: uvicorn src.main:app --reload")
    print("  2. Start the frontend: cd website && npm start")
    print("  3. Visit http://localhost:3000")


if __name__ == "__main__":
    asyncio.run(main())
