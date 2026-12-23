from google import genai
from google.genai import types
from pydantic import BaseModel

from app.core.config import settings
from app.services.llm.base import LLMProvider

class LLMProviderError(Exception):
    pass

class GeminiProvider(LLMProvider):
    def __init__(self):
        if settings.gemini_api_key is None:
            raise LLMProviderError("Gemini API key is not configured")

        self.api_key = settings.gemini_api_key.get_secret_value()
        self.model = settings.gemini_model

    async def generate_structured(self, prompt: str, response_schema: type[BaseModel]) -> BaseModel:
        try:
            async with genai.Client(api_key=self.api_key).aio as client:
                response = await client.models.generate_content(
                    model=self.model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=response_schema,
                        temperature=0
                    )
                )

            if not response.text:
                raise LLMProviderError("Gemini returned an empty response")

            return response_schema.model_validate_json(response.text)
        except LLMProviderError:
            raise
        except Exception as exc:
            raise LLMProviderError("Gemini failed to generate a structured response") from exc