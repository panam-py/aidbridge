import pytest
import asyncio

from app.services.llm.embeddings import GeminiEmbeddingProvider, EmbeddingProviderError

# @pytest.mark.asyncio
# async def test_empty_text_is_rejected():
#     provider = GeminiEmbeddingProvider.__new__(GeminiEmbeddingProvider)

#     with pytest.raises(ValueError):
#         await provider.generate_embedding("", "RETRIEVAL_DOCUMENT")) 

def test_empty_text_is_rejected():
    provider = GeminiEmbeddingProvider.__new__(GeminiEmbeddingProvider)

    with pytest.raises(ValueError):
        asyncio.run(provider.generate_embedding("", "RETRIEVAL_DOCUMENT"))

def test_unsupported_task_type_is_rejected():
    provider = GeminiEmbeddingProvider.__new__(
        GeminiEmbeddingProvider
    )

    with pytest.raises(ValueError):
        import asyncio
        asyncio.run(
            provider.generate_embedding("Some policy text", "INVALID")
        )