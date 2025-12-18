"""
Qdrant Collection Initialization
Script to create and configure the textbook chunks collection in Qdrant.
"""

import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from rag.client import qdrant_client
from rag.embeddings.generator import EmbeddingGenerator


# Collection configuration
COLLECTION_NAME = "textbook_chunks"
VECTOR_SIZE = EmbeddingGenerator.EMBEDDING_DIM  # 384 for MiniLM


def init_collection(recreate: bool = False) -> dict:
    """
    Initialize the textbook chunks collection in Qdrant.

    Args:
        recreate: If True, delete existing collection and create fresh

    Returns:
        Dictionary with collection info and status
    """
    result = {
        "collection_name": COLLECTION_NAME,
        "vector_size": VECTOR_SIZE,
        "action": None,
        "success": False,
    }

    try:
        # Check if collection exists
        existing_info = qdrant_client.get_collection_info(COLLECTION_NAME)

        if existing_info and recreate:
            # Delete existing collection
            qdrant_client.delete_collection(COLLECTION_NAME)
            print(f"Deleted existing collection: {COLLECTION_NAME}")
            existing_info = None

        if existing_info:
            # Collection already exists
            result["action"] = "exists"
            result["success"] = True
            result["vectors_count"] = existing_info.get("vectors_count", 0)
            result["points_count"] = existing_info.get("points_count", 0)
            print(f"Collection '{COLLECTION_NAME}' already exists")
            print(f"  Vectors: {result['vectors_count']}")
            print(f"  Points: {result['points_count']}")
        else:
            # Create new collection
            created = qdrant_client.create_collection_if_not_exists(
                collection_name=COLLECTION_NAME,
                vector_size=VECTOR_SIZE,
            )

            if created:
                result["action"] = "created"
                result["success"] = True
                result["vectors_count"] = 0
                result["points_count"] = 0
                print(f"Created new collection: {COLLECTION_NAME}")
                print(f"  Vector size: {VECTOR_SIZE}")
                print(f"  Distance metric: COSINE")
            else:
                result["action"] = "failed"
                print(f"Failed to create collection: {COLLECTION_NAME}")

    except Exception as e:
        result["action"] = "error"
        result["error"] = str(e)
        print(f"Error initializing collection: {e}")

    return result


def verify_connection() -> bool:
    """
    Verify connection to Qdrant is working.

    Returns:
        True if connection successful, False otherwise
    """
    try:
        import asyncio

        async def check():
            return await qdrant_client.check_connection()

        connected = asyncio.run(check())

        if connected:
            print("Qdrant connection: OK")
        else:
            print("Qdrant connection: FAILED")

        return connected
    except Exception as e:
        print(f"Qdrant connection error: {e}")
        return False


def get_collection_stats() -> dict:
    """
    Get statistics about the textbook chunks collection.

    Returns:
        Dictionary with collection statistics
    """
    info = qdrant_client.get_collection_info(COLLECTION_NAME)

    if info:
        return {
            "exists": True,
            "name": info["name"],
            "vectors_count": info["vectors_count"],
            "points_count": info["points_count"],
            "status": info["status"],
        }
    else:
        return {
            "exists": False,
            "name": COLLECTION_NAME,
        }


def main():
    """Main entry point for collection initialization."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Initialize Qdrant collection for textbook chunks"
    )
    parser.add_argument(
        "--recreate",
        action="store_true",
        help="Delete existing collection and create fresh",
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Only verify connection, don't create collection",
    )
    parser.add_argument(
        "--stats",
        action="store_true",
        help="Show collection statistics",
    )

    args = parser.parse_args()

    print("=" * 50)
    print("Qdrant Collection Initialization")
    print("=" * 50)
    print()

    # Always verify connection first
    if not verify_connection():
        print("\nCannot proceed without Qdrant connection.")
        print("Please check QDRANT_URL and QDRANT_API_KEY in .env")
        sys.exit(1)

    print()

    if args.verify:
        print("Connection verified. Exiting.")
        sys.exit(0)

    if args.stats:
        stats = get_collection_stats()
        print(f"Collection: {stats['name']}")
        if stats["exists"]:
            print(f"  Exists: Yes")
            print(f"  Vectors: {stats['vectors_count']}")
            print(f"  Points: {stats['points_count']}")
            print(f"  Status: {stats['status']}")
        else:
            print(f"  Exists: No")
        sys.exit(0)

    # Initialize collection
    result = init_collection(recreate=args.recreate)

    print()
    print("=" * 50)

    if result["success"]:
        print(f"Collection '{COLLECTION_NAME}' ready!")
        print(f"Action: {result['action']}")
        sys.exit(0)
    else:
        print(f"Failed to initialize collection")
        if "error" in result:
            print(f"Error: {result['error']}")
        sys.exit(1)


if __name__ == "__main__":
    main()
