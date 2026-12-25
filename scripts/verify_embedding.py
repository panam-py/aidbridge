import asyncio

from app.core.config import settings
from app.services.llm.embeddings import GeminiEmbeddingProvider

async def main():
    provider = GeminiEmbeddingProvider()

    policy_text = """
    Applicants must have a monthly household income
    below NGN 100,000 to qualify for temporary assistance.
    """

    embedding = await provider.generate_embedding(policy_text, "RETRIEVAL_DOCUMENT")

    print(f"Model: {settings.gemini_embedding_model}")
    print(f"Embedding dimensions: {len(embedding)}")
    print(f"Embedding: {embedding}")

    assert len(embedding) == 768

    print("Embedding verification successful")

if __name__ == "__main__":
    asyncio.run(main())