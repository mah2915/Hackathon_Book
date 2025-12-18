"""
RAG Retriever
Retrieves relevant chunks from Qdrant based on query embeddings.
"""

from dataclasses import dataclass
from typing import Optional

from rag.client import qdrant_client
from rag.embeddings.generator import embedding_generator
from rag.indexer.init_collection import COLLECTION_NAME


@dataclass
class RetrievedChunk:
    """A chunk retrieved from the vector database."""
    id: str
    chapter_id: str
    chapter_title: str
    chapter_slug: str
    chunk_index: int
    text: str
    token_count: int
    expertise_level: str
    similarity_score: float


@dataclass
class RetrievalResult:
    """Result of a retrieval query."""
    query: str
    chunks: list[RetrievedChunk]
    max_score: float
    is_grounded: bool
    grounding_threshold: float


class RAGRetriever:
    """
    Retrieves relevant chapter chunks based on semantic similarity.

    Uses embedding-based search in Qdrant to find the most relevant
    content for answering user questions.
    """

    DEFAULT_TOP_K = 5
    GROUNDING_THRESHOLD = 0.20  # Minimum similarity score for grounded answers (lowered from 0.35)

    def __init__(
        self,
        top_k: int = DEFAULT_TOP_K,
        grounding_threshold: float = GROUNDING_THRESHOLD,
    ):
        """
        Initialize the retriever.

        Args:
            top_k: Number of chunks to retrieve
            grounding_threshold: Minimum similarity for grounded response
        """
        self.top_k = top_k
        self.grounding_threshold = grounding_threshold

    def retrieve(
        self,
        query: str,
        expertise_level: Optional[str] = None,
        chapter_id: Optional[str] = None,
        top_k: Optional[int] = None,
    ) -> RetrievalResult:
        """
        Retrieve relevant chunks for a query.

        Args:
            query: User's question
            expertise_level: Filter by expertise level (beginner/intermediate/expert)
            chapter_id: Filter by specific chapter
            top_k: Override default number of results

        Returns:
            RetrievalResult with chunks and grounding status
        """
        # Generate query embedding
        query_embedding = embedding_generator.generate(query)

        # Build filter conditions - only use chapter_id filter as it's more reliable
        # expertise_level filtering requires a payload index which may not exist
        filter_conditions = {}
        if chapter_id:
            filter_conditions["chapter_id"] = chapter_id

        # Search in Qdrant
        k = top_k or self.top_k
        try:
            results = qdrant_client.search(
                collection_name=COLLECTION_NAME,
                query_vector=query_embedding,
                limit=k,
                filter_conditions=filter_conditions if filter_conditions else None,
            )
        except Exception as e:
            # If search fails (e.g., empty collection or missing index), return empty results
            print(f"Qdrant search error: {e}")
            results = []

        # Convert to RetrievedChunk objects
        chunks = []
        max_score = 0.0

        for result in results:
            payload = result["payload"]
            score = result["score"]

            chunk = RetrievedChunk(
                id=result["id"],
                chapter_id=payload["chapter_id"],
                chapter_title=payload["chapter_title"],
                chapter_slug=payload["chapter_slug"],
                chunk_index=payload["chunk_index"],
                text=payload["text"],
                token_count=payload["token_count"],
                expertise_level=payload["expertise_level"],
                similarity_score=score,
            )
            chunks.append(chunk)
            max_score = max(max_score, score)

        # Determine if response should be grounded
        is_grounded = max_score >= self.grounding_threshold

        # Debug logging to help diagnose retrieval issues
        print(f"[RAG Debug] Query: {query[:50]}...")
        print(f"[RAG Debug] Retrieved {len(chunks)} chunks, max_score: {max_score:.3f}, threshold: {self.grounding_threshold}, is_grounded: {is_grounded}")

        return RetrievalResult(
            query=query,
            chunks=chunks,
            max_score=max_score,
            is_grounded=is_grounded,
            grounding_threshold=self.grounding_threshold,
        )

    def get_context_for_llm(
        self,
        query: str,
        expertise_level: Optional[str] = None,
        chapter_id: Optional[str] = None,
        max_tokens: int = 2000,
    ) -> dict:
        """
        Get formatted context for LLM prompt construction.

        Args:
            query: User's question
            expertise_level: Filter by expertise level
            chapter_id: Filter by specific chapter
            max_tokens: Maximum tokens to include in context

        Returns:
            Dictionary with context, citations, and grounding info
        """
        result = self.retrieve(
            query=query,
            expertise_level=expertise_level,
            chapter_id=chapter_id,
        )

        # Build context string from chunks
        context_parts = []
        citations = []
        total_tokens = 0

        for chunk in result.chunks:
            # Check if adding this chunk would exceed token limit
            if total_tokens + chunk.token_count > max_tokens:
                break

            # Add chunk to context
            context_parts.append(
                f"[From Chapter: {chunk.chapter_title}]\n{chunk.text}"
            )
            total_tokens += chunk.token_count

            # Add citation info
            citations.append({
                "chunk_id": chunk.id,
                "chapter_id": chunk.chapter_id,
                "chapter_title": chunk.chapter_title,
                "chapter_slug": chunk.chapter_slug,
                "text_preview": chunk.text[:200] + "..." if len(chunk.text) > 200 else chunk.text,
                "similarity_score": chunk.similarity_score,
            })

        context = "\n\n---\n\n".join(context_parts)

        return {
            "context": context,
            "citations": citations,
            "is_grounded": result.is_grounded,
            "max_score": result.max_score,
            "chunks_used": len(context_parts),
            "total_tokens": total_tokens,
        }

    def check_collection_status(self) -> dict:
        """
        Check the status of the vector collection.

        Returns:
            Dictionary with collection statistics
        """
        info = qdrant_client.get_collection_info(COLLECTION_NAME)

        if info:
            return {
                "exists": True,
                "collection_name": COLLECTION_NAME,
                "vectors_count": info.get("vectors_count", 0),
                "points_count": info.get("points_count", 0),
                "status": info.get("status", "unknown"),
            }
        else:
            return {
                "exists": False,
                "collection_name": COLLECTION_NAME,
            }


# Global retriever instance
retriever = RAGRetriever()
