"""
RAG Indexer Package
Scripts for initializing and populating the vector database.
"""

from rag.indexer.init_collection import (
    init_collection,
    verify_connection,
    get_collection_stats,
    COLLECTION_NAME,
    VECTOR_SIZE,
)
from rag.indexer.chunker import chunker, ChapterChunker, Chunk

__all__ = [
    "init_collection",
    "verify_connection",
    "get_collection_stats",
    "COLLECTION_NAME",
    "VECTOR_SIZE",
    "chunker",
    "ChapterChunker",
    "Chunk",
]
