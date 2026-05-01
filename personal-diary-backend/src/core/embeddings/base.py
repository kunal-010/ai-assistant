import abc


class BaseEmbeddingProvider(abc.ABC):
    @abc.abstractmethod
    async def generate_embeddings(self, contents: list[str]) -> list[list[float]]:
        pass
