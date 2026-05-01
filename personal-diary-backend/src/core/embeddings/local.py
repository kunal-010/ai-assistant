from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING

import numpy as np

from .base import BaseEmbeddingProvider

if TYPE_CHECKING:
    from sentence_transformers import SentenceTransformer


TARGET_VECTOR_DIMENSION = 1536


class LocalEmbeddingProvider(BaseEmbeddingProvider):
    def __init__(self, model_name: str, cache_folder: str):
        self.model_name = model_name
        self.cache_folder = cache_folder
        self._model: SentenceTransformer | None = None

    def normalize(self, vec: np.ndarray) -> np.ndarray:
        norm = np.linalg.norm(vec)
        if norm == 0:
            return vec
        return vec / norm

    def _pad_or_truncate(self, vec: np.ndarray) -> np.ndarray:
        if vec.shape[0] == TARGET_VECTOR_DIMENSION:
            return vec
        if vec.shape[0] > TARGET_VECTOR_DIMENSION:
            return vec[:TARGET_VECTOR_DIMENSION]
        padding = np.zeros(TARGET_VECTOR_DIMENSION - vec.shape[0], dtype=vec.dtype)
        return np.concatenate((vec, padding))

    def _load_model(self) -> SentenceTransformer:
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
            except ImportError as error:
                raise RuntimeError(
                    "sentence-transformers is required for local embeddings. "
                    "Install dependencies from requirements.txt."
                ) from error

            try:
                self._model = SentenceTransformer(
                    self.model_name,
                    cache_folder=self.cache_folder,
                )
            # Depends on runtime model setup and external model downloads.
            except Exception as error:  # pragma: no cover
                raise RuntimeError(
                    "Failed to load local embedding model. "
                    "Ensure the model name is valid "
                    "and that network is available for first-time download."
                ) from error
        return self._model

    async def generate_embeddings(self, contents: list[str]) -> list[list[float]]:
        if not contents:
            return []

        model = await asyncio.to_thread(self._load_model)
        encoded = await asyncio.to_thread(
            model.encode,
            contents,
            convert_to_numpy=True,
            show_progress_bar=False,
        )
        vectors = np.asarray(encoded)

        processed_vectors: list[list[float]] = []
        for vector in vectors:
            normalized = self.normalize(np.asarray(vector, dtype=np.float32))
            resized = self._pad_or_truncate(normalized)
            processed_vectors.append(resized.tolist())
        return processed_vectors
