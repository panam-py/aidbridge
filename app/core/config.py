from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr

class Settings(BaseSettings):
    app_env: str = "development"
    database_url: str

    gemini_api_key: SecretStr | None = None
    # gemini_model: str = "gemini-3.8-flash"
    gemini_model: str = "gemini-3.5-flash-lite"

    gemini_embedding_model: str = "gemini-embedding-001"
    gemini_embedding_dimensions: int = 768

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()