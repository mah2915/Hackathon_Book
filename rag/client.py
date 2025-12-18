"""
Qdrant Client Wrapper
Connection management for Qdrant Cloud vector database.
"""

from typing import Optional

from qdrant_client import QdrantClient
from qdrant_client.http import models
from qdrant_client.http.exceptions import UnexpectedResponse

from src.config.settings import settings


class QdrantClientWrapper:
    """
    Wrapper for Qdrant client with connection management.

    Provides methods for collection management and vector operations.
    """

    def __init__(self):
        """Initialize Qdrant client with settings."""
        self._client: Optional[QdrantClient] = None

    @property
    def client(self) -> QdrantClient:
        """
        Get or create Qdrant client instance.

        Returns:
            QdrantClient instance
        """
        if self._client is None:
            if settings.qdrant_api_key:
                # Cloud connection with API key
                self._client = QdrantClient(
                    url=settings.qdrant_url,
                    api_key=settings.qdrant_api_key,
                )
            else:
                # Local connection without API key
                self._client = QdrantClient(
                    url=settings.qdrant_url,
                )
        return self._client

    def close(self) -> None:
        """Close the Qdrant client connection."""
        if self._client is not None:
            self._client.close()
            self._client = None

    async def check_connection(self) -> bool:
        """
        Check if Qdrant connection is healthy.

        Returns:
            True if connection is successful, False otherwise
        """
        try:
            self.client.get_collections()
            return True
        except Exception:
            return False

    def create_collection_if_not_exists(
        self,
        collection_name: str,
        vector_size: int = 384,  # MiniLM default
    ) -> bool:
        """
        Create a collection if it doesn't exist.

        Args:
            collection_name: Name of the collection
            vector_size: Dimension of vectors (384 for MiniLM)

        Returns:
            True if collection was created, False if it already existed
        """
        try:
            self.client.get_collection(collection_name)
            return False  # Already exists
        except UnexpectedResponse:
            # Collection doesn't exist, create it
            self.client.create_collection(
                collection_name=collection_name,
                vectors_config=models.VectorParams(
                    size=vector_size,
                    distance=models.Distance.COSINE,
                ),
            )
            return True

    def delete_collection(self, collection_name: str) -> bool:
        """
        Delete a collection.

        Args:
            collection_name: Name of the collection to delete

        Returns:
            True if deleted, False if it didn't exist
        """
        try:
            self.client.delete_collection(collection_name)
            return True
        except UnexpectedResponse:
            return False

    def upsert_vectors(
        self,
        collection_name: str,
        ids: list[str],
        vectors: list[list[float]],
        payloads: list[dict],
    ) -> None:
        """
        Upsert vectors into a collection.

        Args:
            collection_name: Name of the collection
            ids: List of unique IDs for each vector
            vectors: List of vector embeddings
            payloads: List of metadata payloads
        """
        points = [
            models.PointStruct(
                id=id_,
                vector=vector,
                payload=payload,
            )
            for id_, vector, payload in zip(ids, vectors, payloads)
        ]

        self.client.upsert(
            collection_name=collection_name,
            points=points,
        )

    def search(
        self,
        collection_name: str,
        query_vector: list[float],
        limit: int = 5,
        filter_conditions: Optional[dict] = None,
    ) -> list[dict]:
        """
        Search for similar vectors.

        Args:
            collection_name: Name of the collection
            query_vector: Query embedding
            limit: Maximum number of results
            filter_conditions: Optional filter conditions

        Returns:
            List of search results with id, score, and payload
        """
        query_filter = None
        if filter_conditions:
            must_conditions = []
            for key, value in filter_conditions.items():
                must_conditions.append(
                    models.FieldCondition(
                        key=key,
                        match=models.MatchValue(value=value),
                    )
                )
            query_filter = models.Filter(must=must_conditions)

        # Use query_points for newer qdrant-client versions
        response = self.client.query_points(
            collection_name=collection_name,
            query=query_vector,
            limit=limit,
            query_filter=query_filter,
        )

        return [
            {
                "id": str(point.id),
                "score": point.score,
                "payload": point.payload,
            }
            for point in response.points
        ]

    def get_collection_info(self, collection_name: str) -> Optional[dict]:
        """
        Get information about a collection.

        Args:
            collection_name: Name of the collection

        Returns:
            Collection info dict or None if not found
        """
        try:
            info = self.client.get_collection(collection_name)
            # Handle both old and new qdrant-client API versions
            vectors_count = getattr(info, 'vectors_count', None)
            if vectors_count is None:
                vectors_count = getattr(info, 'points_count', 0)
            points_count = getattr(info, 'points_count', 0)
            status = getattr(info, 'status', 'unknown')
            return {
                "name": collection_name,
                "vectors_count": vectors_count,
                "points_count": points_count,
                "status": status,
            }
        except UnexpectedResponse:
            return None


# Global client instance
qdrant_client = QdrantClientWrapper()
