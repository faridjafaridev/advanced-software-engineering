"""
Configuration management using Pydantic Settings.
Implements configuration pattern from Sommerville Ch. 16 (Software Reuse).
"""

import os
from functools import lru_cache
from typing import List

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="COMPUFLOW_",
        extra="ignore",
    )

    # Service metadata
    service_name: str = Field(default="compuflow-service", description="Service name")
    service_version: str = Field(default="0.1.0", description="Service version")
    environment: str = Field(
        default="development",
        description="Deployment environment",
    )

    # Server configuration
    host: str = Field(default="0.0.0.0", description="Server host")
    port: int = Field(default=8000, ge=1, le=65535, description="Server port")
    workers: int = Field(default=1, ge=1, description="Number of worker processes")
    log_level: str = Field(
        default="INFO",
        description="Logging level",
    )

    # Database configuration
    database_url: str = Field(
        default="sqlite+aiosqlite:///./data/compuflow.db",
        description="Database connection URL",
    )

    # Security
    secret_key: str = Field(
        default="change-me-in-production-with-a-strong-random-key",
        description="Secret key for token signing",
    )
    token_expire_seconds: int = Field(default=3600, ge=60, description="Token expiration in seconds")

    # CORS settings
    cors_origins: List[str] = Field(
        default_factory=lambda: ["http://localhost:3000", "http://localhost:8000"],
        description="Allowed CORS origins",
    )

    # Rate limiting
    rate_limit_requests: int = Field(default=100, ge=1, description="Max requests per window")
    rate_limit_window_seconds: int = Field(default=60, ge=1, description="Rate limit window in seconds")

    # Idempotency
    idempotency_key_ttl: int = Field(default=86400, ge=1, description="Idempotency key TTL in seconds")

    # Distributed node settings
    node_lease_duration_seconds: int = Field(default=300, ge=5, description="Node lease duration")
    sync_interval_seconds: int = Field(default=60, ge=1, description="Sync interval")
    max_node_sync_retries: int = Field(default=3, ge=0, description="Max sync retries")

    # Logging configuration
    log_format: str = Field(
        default="json",
        description="Log format",
    )
    log_dateformat: str = Field(default="%Y-%m-%dT%H:%M:%SZ", description="Log date format")

    @field_validator("environment")
    @classmethod
    def validate_environment(cls, v: str) -> str:
        """Validate environment is a known value."""
        if v not in ["development", "testing", "staging", "production"]:
            raise ValueError(f"Invalid environment: {v}")
        return v

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: str | List[str]) -> List[str]:
        """Parse CORS origins from string or list."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        if isinstance(v, list):
            return v
        return []


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()  # type: ignore[no-any-return]


# Backward compatibility
settings = get_settings()
