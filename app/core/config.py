from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Application
    app_name: str = "Fit Finder API"
    debug: bool = False

    # Database (Supabase)
    database_url: str

    # AWS S3
    aws_access_key_id: str
    aws_secret_access_key: str
    aws_region: str = "us-east-1"
    s3_bucket_name: str = "fit-finder-images"
    s3_presigned_url_expiry: int = 3600  # 1 hour

    # Google Gemini
    gemini_api_key: str

    # SerpAPI (Google Lens)
    serpapi_api_key: str

    # Bing Search (optional fallback)
    bing_api_key: str | None = None

    @property
    def async_database_url(self) -> str:
        """Convert database URL to async format for asyncpg."""
        url = self.database_url
        if url.startswith("postgresql://"):
            return url.replace("postgresql://", "postgresql+asyncpg://", 1)
        if url.startswith("postgres://"):
            return url.replace("postgres://", "postgresql+asyncpg://", 1)
        return url


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
