"""Embedding service for semantic similarity checks (T-003)."""

import logging
from typing import Any

import numpy as np

from src.config import BACK_TRANSLATION_SIMILARITY_THRESHOLD

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Wrapper around sentence-transformers for embedding generation.

    Used primarily for back-translation similarity checks in translation evals.
    """

    def __init__(self, model_name: str = "all-MiniLM-L6-v2") -> None:
        self._model: Any = None
        self._model_name = model_name

    def _ensure_model(self) -> None:
        """Lazy-load the sentence-transformer model."""
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer

                self._model = SentenceTransformer(self._model_name)
                logger.info(f"Loaded embedding model: {self._model_name}")
            except ImportError:
                raise ImportError(
                    "sentence-transformers is required for embedding checks. "
                    "Install with: pip install sentence-transformers"
                )

    def encode(self, text: str) -> np.ndarray:
        """Encode text into an embedding vector.

        Args:
            text: The text to encode.

        Returns:
            Numpy array of the embedding.
        """
        self._ensure_model()
        return self._model.encode(text, convert_to_numpy=True)

    def cosine_similarity(self, text_a: str, text_b: str) -> float:
        """Calculate cosine similarity between two texts.

        Args:
            text_a: First text.
            text_b: Second text.

        Returns:
            Cosine similarity score between 0 and 1.
        """
        vec_a = self.encode(text_a)
        vec_b = self.encode(text_b)

        dot_product = np.dot(vec_a, vec_b)
        norm_a = np.linalg.norm(vec_a)
        norm_b = np.linalg.norm(vec_b)

        if norm_a == 0 or norm_b == 0:
            return 0.0

        return float(dot_product / (norm_a * norm_b))

    def check_similarity(
        self,
        text_a: str,
        text_b: str,
        threshold: float = BACK_TRANSLATION_SIMILARITY_THRESHOLD,
    ) -> tuple[bool, float]:
        """Check if two texts meet the similarity threshold.

        Args:
            text_a: First text.
            text_b: Second text.
            threshold: Minimum similarity score (default from config).

        Returns:
            Tuple of (passed, score).
        """
        score = self.cosine_similarity(text_a, text_b)
        return score >= threshold, score
