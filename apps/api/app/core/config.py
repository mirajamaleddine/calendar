from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Database
    database_url: str

    # Auth
    clerk_jwks_url: str

    # AI
    openai_api_key: str

    # CORS
    allowed_origins: str = "http://localhost:5173"

    # Dev
    dev_bypass_auth: bool = False  # set DEV_BYPASS_AUTH=true to skip JWT in local dev

    # Misc
    log_level: str = "info"

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",")]


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
