"""
MiniLM Embedding Generator
Generate text embeddings using sentence-transformers MiniLM model.
"""

from typing import Optional

from sentence_transformers import SentenceTransformer


class EmbeddingGenerator:
    """
    Generate embeddings using MiniLM model.

    Uses all-MiniLM-L6-v2 which produces 384-dimensional embeddings.
    Optimized for semantic similarity and fast inference.
    """

    MODEL_NAME = "all-MiniLM-L6-v2"
    EMBEDDING_DIM = 384

    def __init__(self):
        """Initialize the embedding generator."""
        self._model: Optional[SentenceTransformer] = None

    @property
    def model(self) -> SentenceTransformer:
        """
        Lazy load the model on first use.

        Returns:
            Loaded SentenceTransformer model
        """
        if self._model is None:
            self._model = SentenceTransformer(self.MODEL_NAME)
        return self._model

    def generate(self, text: str) -> list[float]:
        """
        Generate embedding for a single text.

        Args:
            text: Input text to embed

        Returns:
            List of floats representing the embedding vector
        """
        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding.tolist()

    def generate_batch(self, texts: list[str]) -> list[list[float]]:
        """
        Generate embeddings for multiple texts.

        More efficient than calling generate() in a loop.

        Args:
            texts: List of input texts

        Returns:
            List of embedding vectors
        """
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return embeddings.tolist()

    def get_embedding_dim(self) -> int:
        """
        Get the dimension of embeddings produced by this model.

        Returns:
            Embedding dimension (384 for MiniLM)
        """
        return self.EMBEDDING_DIM


# Global generator instance
embedding_generator = EmbeddingGenerator()
