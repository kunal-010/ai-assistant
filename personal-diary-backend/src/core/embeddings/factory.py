from src.core.config import EmbeddingProvider, Environment, settings

from .base import BaseEmbeddingProvider


def resolve_embedding_provider_name() -> EmbeddingProvider:
    if settings.EMBEDDING_PROVIDER is not None:
        return settings.EMBEDDING_PROVIDER
    if settings.ENVIRONMENT == Environment.LOCAL:
        return EmbeddingProvider.LOCAL
    return EmbeddingProvider.GEMINI


def _build_embedding_provider() -> BaseEmbeddingProvider:
    provider_name = resolve_embedding_provider_name()

    if provider_name == EmbeddingProvider.LOCAL:
        from .local import LocalEmbeddingProvider

        return LocalEmbeddingProvider(
            model_name=settings.LOCAL_EMBEDDING_MODEL_NAME,
            cache_folder=settings.LOCAL_EMBEDDING_CACHE_DIR,
        )

    if not settings.GEMINI_API_KEY:
        raise ValueError(
            "GEMINI_API_KEY is required when the gemini embedding provider is active."
        )

    from .gemini import GeminiEmbeddingProvider

    return GeminiEmbeddingProvider(api_key=settings.GEMINI_API_KEY)


# Singleton instance initialized with the application settings
embedding_provider = _build_embedding_provider()


def get_embedding_provider() -> BaseEmbeddingProvider:
    return embedding_provider
