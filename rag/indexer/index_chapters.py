"""
Chapter Indexing Script
Embeds and stores chapter chunks in Qdrant vector database.
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from rag.client import qdrant_client
from rag.embeddings.generator import embedding_generator
from rag.indexer.chunker import chunker, Chunk
from rag.indexer.init_collection import COLLECTION_NAME, init_collection


async def get_chapters_from_db() -> list[dict]:
    """
    Fetch all chapters from the database.

    Returns:
        List of chapter dictionaries with all content variants
    """
    from src.config.database import get_db_context

    async with get_db_context() as db:
        from sqlalchemy import select
        from src.models.chapter import Chapter

        query = select(Chapter).order_by(Chapter.order)
        result = await db.execute(query)
        chapters = result.scalars().all()

        return [
            {
                "id": chapter.id,
                "title": chapter.title,
                "slug": chapter.slug,
                "order": chapter.order,
                "content_beginner": chapter.content_beginner,
                "content_intermediate": chapter.content_intermediate,
                "content_expert": chapter.content_expert,
            }
            for chapter in chapters
        ]


def chunk_chapters(chapters: list[dict]) -> list[Chunk]:
    """
    Chunk all chapters into indexable pieces.

    Args:
        chapters: List of chapter dictionaries

    Returns:
        List of all chunks from all chapters
    """
    all_chunks = []

    for chapter in chapters:
        chunks = chunker.chunk_chapter(
            chapter_id=chapter["id"],
            chapter_title=chapter["title"],
            chapter_slug=chapter["slug"],
            content_beginner=chapter["content_beginner"],
            content_intermediate=chapter["content_intermediate"],
            content_expert=chapter["content_expert"],
        )
        all_chunks.extend(chunks)
        print(f"  Chapter {chapter['order']}: {chapter['title']} -> {len(chunks)} chunks")

    return all_chunks


def embed_chunks(chunks: list[Chunk], batch_size: int = 32) -> list[list[float]]:
    """
    Generate embeddings for all chunks.

    Args:
        chunks: List of chunks to embed
        batch_size: Number of chunks to embed at once

    Returns:
        List of embedding vectors
    """
    all_embeddings = []
    texts = [chunk.text for chunk in chunks]

    print(f"  Generating embeddings for {len(texts)} chunks...")

    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        embeddings = embedding_generator.generate_batch(batch)
        all_embeddings.extend(embeddings)

        progress = min(i + batch_size, len(texts))
        print(f"    Progress: {progress}/{len(texts)}")

    return all_embeddings


def index_chunks(chunks: list[Chunk], embeddings: list[list[float]]) -> int:
    """
    Store chunks and embeddings in Qdrant.

    Args:
        chunks: List of chunks
        embeddings: Corresponding embedding vectors

    Returns:
        Number of chunks indexed
    """
    # Prepare data for Qdrant
    ids = [chunk.id for chunk in chunks]
    payloads = [
        {
            "chapter_id": chunk.chapter_id,
            "chapter_title": chunk.chapter_title,
            "chapter_slug": chunk.chapter_slug,
            "chunk_index": chunk.chunk_index,
            "text": chunk.text,
            "token_count": chunk.token_count,
            "expertise_level": chunk.expertise_level,
            "start_index": chunk.start_index,
            "end_index": chunk.end_index,
        }
        for chunk in chunks
    ]

    # Upsert in batches to avoid memory issues
    batch_size = 100
    total_indexed = 0

    for i in range(0, len(ids), batch_size):
        batch_ids = ids[i:i + batch_size]
        batch_vectors = embeddings[i:i + batch_size]
        batch_payloads = payloads[i:i + batch_size]

        qdrant_client.upsert_vectors(
            collection_name=COLLECTION_NAME,
            ids=batch_ids,
            vectors=batch_vectors,
            payloads=batch_payloads,
        )

        total_indexed += len(batch_ids)
        print(f"  Indexed: {total_indexed}/{len(ids)}")

    return total_indexed


async def index_all_chapters(recreate: bool = False) -> dict:
    """
    Full indexing pipeline: fetch chapters, chunk, embed, and store.

    Args:
        recreate: If True, recreate the collection first

    Returns:
        Dictionary with indexing statistics
    """
    result = {
        "chapters": 0,
        "chunks": 0,
        "indexed": 0,
        "success": False,
    }

    try:
        # Step 1: Initialize/verify collection
        print("\n1. Initializing Qdrant collection...")
        init_result = init_collection(recreate=recreate)
        if not init_result["success"]:
            print("Failed to initialize collection")
            return result

        # Step 2: Fetch chapters from database
        print("\n2. Fetching chapters from database...")
        chapters = await get_chapters_from_db()
        result["chapters"] = len(chapters)

        if not chapters:
            print("No chapters found in database")
            result["success"] = True  # Not an error, just no data
            return result

        print(f"  Found {len(chapters)} chapters")

        # Step 3: Chunk chapters
        print("\n3. Chunking chapter content...")
        chunks = chunk_chapters(chapters)
        result["chunks"] = len(chunks)
        print(f"  Total chunks: {len(chunks)}")

        # Step 4: Generate embeddings
        print("\n4. Generating embeddings...")
        embeddings = embed_chunks(chunks)

        # Step 5: Index in Qdrant
        print("\n5. Indexing chunks in Qdrant...")
        indexed = index_chunks(chunks, embeddings)
        result["indexed"] = indexed

        result["success"] = True
        print(f"\nIndexing complete!")
        print(f"  Chapters: {result['chapters']}")
        print(f"  Chunks: {result['chunks']}")
        print(f"  Indexed: {result['indexed']}")

    except Exception as e:
        result["error"] = str(e)
        print(f"\nIndexing error: {e}")

    return result


def main():
    """Main entry point for chapter indexing."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Index textbook chapters into Qdrant vector database"
    )
    parser.add_argument(
        "--recreate",
        action="store_true",
        help="Recreate collection before indexing (deletes existing data)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be indexed without actually indexing",
    )

    args = parser.parse_args()

    print("=" * 60)
    print("Chapter Indexing Script")
    print("=" * 60)

    if args.dry_run:
        print("\n[DRY RUN MODE - No data will be indexed]\n")

        async def dry_run():
            chapters = await get_chapters_from_db()
            print(f"Would index {len(chapters)} chapters:")
            for ch in chapters:
                print(f"  - Chapter {ch['order']}: {ch['title']}")

            if chapters:
                chunks = chunk_chapters(chapters)
                print(f"\nTotal chunks that would be created: {len(chunks)}")

        asyncio.run(dry_run())
    else:
        result = asyncio.run(index_all_chapters(recreate=args.recreate))

        print("\n" + "=" * 60)
        if result["success"]:
            print("Indexing completed successfully!")
            sys.exit(0)
        else:
            print("Indexing failed!")
            if "error" in result:
                print(f"Error: {result['error']}")
            sys.exit(1)


if __name__ == "__main__":
    main()
