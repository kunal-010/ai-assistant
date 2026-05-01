import numpy as np
from google import genai
from google.genai import types

from .base import BaseEmbeddingProvider


class GeminiEmbeddingProvider(BaseEmbeddingProvider):
    def __init__(self, api_key: str):
        self.client = genai.Client(api_key=api_key)

    def normalize(self, vec):
        norm = np.linalg.norm(vec)
        if norm == 0:
            return vec
        return vec / norm

    async def generate_embeddings(self, contents: list[str]) -> list[list[float]]:
        response = await self.client.aio.models.embed_content(
            model="gemini-embedding-001",
            contents=contents,
            config=types.EmbedContentConfig(
                output_dimensionality=1536, task_type="SEMANTIC_SIMILARITY"
            ),
        )
        return [self.normalize(e.values) for e in response.embeddings]
