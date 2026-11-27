from pathlib import Path
from typing import Literal, Self
from urllib.parse import urlsplit

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


LOCAL_FRONTEND_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
LOCAL_TRUSTED_HOSTS = ["localhost", "127.0.0.1", "testserver"]


class Settings(BaseSettings):
    app_name: str = Field(min_length=1)
    app_env: Literal["development", "test", "production"] = "development"
    debug: bool = False
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    database_url: str = Field(min_length=1, repr=False)

    redis_url: str = Field(min_length=1, repr=False)

    qdrant_url: str = Field(min_length=1, repr=False)
    qdrant_api_key: str | None = Field(default=None, repr=False)

    jwt_secret: str = Field(min_length=1, repr=False)

    jwt_algorithm: Literal["HS256"] = "HS256"

    access_token_expire_minutes: int = Field(default=30, gt=0)

    frontend_origins: list[str] = Field(
        default_factory=lambda: LOCAL_FRONTEND_ORIGINS.copy()
    )

    trusted_hosts: list[str] = Field(
        default_factory=lambda: LOCAL_TRUSTED_HOSTS.copy()
    )

    auth_rate_limit_enabled: bool | None = None

    auth_rate_limit_attempts: int = Field(default=10, gt=0)

    auth_rate_limit_window_seconds: int = Field(default=60, gt=0)

    health_check_timeout_seconds: int = Field(default=2, ge=1, le=10)

    @property
    def QDRANT_URL(self) -> str:
        return self.qdrant_url

    GEMINI_API_KEY: str | None = Field(default=None, repr=False)

    GEMINI_MODEL: str = "gemini-2.5-flash"

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[2] / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        hide_input_in_errors=True,
    )

    @field_validator("frontend_origins")
    @classmethod
    def validate_frontend_origins(cls, origins: list[str]) -> list[str]:
        normalized: list[str] = []
        for origin in origins:
            parsed = urlsplit(origin)
            if (
                parsed.scheme not in {"http", "https"}
                or not parsed.hostname
                or parsed.username is not None
                or parsed.password is not None
                or parsed.query
                or parsed.fragment
                or parsed.path not in {"", "/"}
            ):
                raise ValueError(
                    "FRONTEND_ORIGINS must contain exact HTTP(S) origins"
                )
            value = origin.rstrip("/")
            if value not in normalized:
                normalized.append(value)
        if not normalized:
            raise ValueError("FRONTEND_ORIGINS must not be empty")
        return normalized

    @field_validator("trusted_hosts")
    @classmethod
    def validate_trusted_hosts(cls, hosts: list[str]) -> list[str]:
        normalized: list[str] = []
        for host in hosts:
            value = host.strip().lower()
            candidate = value[2:] if value.startswith("*.") else value
            if (
                not candidate
                or value == "*"
                or "://" in value
                or "/" in value
                or any(character.isspace() for character in value)
            ):
                raise ValueError(
                    "TRUSTED_HOSTS must contain hostnames without schemes or paths"
                )
            if value not in normalized:
                normalized.append(value)
        if not normalized:
            raise ValueError("TRUSTED_HOSTS must not be empty")
        return normalized

    @classmethod
    def settings_customise_sources(
        cls, settings_cls, init_settings, env_settings,
        dotenv_settings, file_secret_settings,
    ):
        # Production must be selected outside the local development .env file.
        app_env = init_settings().get("app_env", env_settings().get("app_env"))
        if app_env == "production":
            return init_settings, env_settings, file_secret_settings
        if app_env is None and dotenv_settings().get("app_env") == "production":
            raise ValueError("Set APP_ENV=production in the process environment")
        return init_settings, env_settings, dotenv_settings, file_secret_settings

    @model_validator(mode="after")
    def validate_production(self) -> Self:
        if self.auth_rate_limit_enabled is None:
            self.auth_rate_limit_enabled = self.app_env == "production"
        if self.app_env == "production":
            if self.debug:
                raise ValueError("DEBUG must be false in production")
            if self.log_level == "DEBUG":
                raise ValueError("LOG_LEVEL must not be DEBUG in production")
            if len(self.jwt_secret) < 32:
                raise ValueError("Production JWT_SECRET must contain at least 32 characters")
            if self.frontend_origins == LOCAL_FRONTEND_ORIGINS:
                raise ValueError("Configure FRONTEND_ORIGINS for production")
            if self.trusted_hosts == LOCAL_TRUSTED_HOSTS:
                raise ValueError("Configure TRUSTED_HOSTS for production")
            if not self.auth_rate_limit_enabled:
                raise ValueError(
                    "Authentication rate limiting must be enabled in production"
                )
        return self


settings = Settings()
