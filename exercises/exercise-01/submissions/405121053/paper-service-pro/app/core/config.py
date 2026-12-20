"""Central configuration (12-factor): every setting comes from env vars / .env."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Paper Service"
    database_url: str = "sqlite:///./paper_service.db"
    secret_key: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    bcrypt_rounds: int = 12
    log_level: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    return Settings()
