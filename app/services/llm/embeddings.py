from google import genai
from google.genai import types

from app.core.config import settings

class EmbeddingProviderError(Exception):
    pass

class GeminiEmbeddingProvider:
    def __init__(self):
        if settings.gemini_api_key is None:
            raise EmbeddingProviderError("Gemini API key is not configured")

        self.api_key = settings.gemini_api_key.get_secret_value()
        self.model = settings.gemini_embedding_model
        self.dimensions = settings.gemini_embedding_dimensions


    async def generate_embedding(self, text: str, task_type: str) -> list[float]:
        if not text.strip():
            raise ValueError("cannot generate an embedding for empty text.")

        if task_type not in {"RETRIEVAL_DOCUMENT", "RETRIEVAL_QUERY"}:
            raise ValueError("Unsupported embedding task type.")

        try:
            async with genai.Client(api_key=self.api_key).aio as client:
                response = await client.models.embed_content(model=self.model, contents=text, config=types.EmbedContentConfig(task_type=task_type, output_dimensionality=self.dimensions))

                if not response.embeddings:
                    raise EmbeddingProviderError("Gemini returned no embeddings")

                embedding = response.embeddings[0].values

                if len(embedding) != self.dimensions:
                    raise EmbeddingProviderError(f"Expected {self.dimensions} dimensions, received {len(embedding)}")

                return embedding
        except EmbeddingProviderError:
            raise
        except Exception as exc:
            raise EmbeddingProviderError("Gemini failed to generate an embedding.") from exc