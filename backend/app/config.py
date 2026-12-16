from pathlib import Path

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[2] / ".env",
        extra="ignore",
        hide_input_in_errors=True,
    )

    database_url: SecretStr
    jwt_secret_key: SecretStr
    jwt_access_token_expire_minutes: int = Field(60, gt=0)
    cors_allowed_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    max_pdf_size_bytes: int = Field(10 * 1024 * 1024, gt=0)
    max_extracted_text_chars: int = Field(100_000, gt=0)
    ai_generation_timeout_seconds: float = Field(60, gt=0, allow_inf_nan=False)
    openai_api_key: SecretStr | None = None
    openai_model: str | None = None
    telegram_bot_token: SecretStr | None = None
    telegram_chat_id: str | None = None

    @field_validator("database_url")
    @classmethod
    def require_postgresql(cls, value: SecretStr) -> SecretStr:
        try:
            driver = make_url(value.get_secret_value()).drivername
        except Exception:
            driver = None
        if driver != "postgresql+psycopg":
            raise ValueError("Use a postgresql+psycopg database URL")
        return value

    @field_validator("jwt_secret_key")
    @classmethod
    def require_secret(cls, value: SecretStr) -> SecretStr:
        if len(value.get_secret_value().encode()) < 32:
            raise ValueError("JWT_SECRET_KEY must contain at least 32 bytes")
        return value

    @field_validator("cors_allowed_origins")
    @classmethod
    def require_explicit_origins(cls, values: list[str]) -> list[str]:
        if "*" in values:
            raise ValueError("CORS origins must be explicit")
        return values
