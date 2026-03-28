"""Settings from environment (repo `.env` and optional `backend/.env`)."""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

from pydantic import AliasChoices, Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/app/core/settings.py -> parents[2] == backend/, parents[3] == repo root
_BACKEND_ROOT: Path = Path(__file__).resolve().parents[2]
_REPO_ROOT: Path = Path(__file__).resolve().parents[3]

# Bare AI Studio style ids like ``gemini-2.0-flash`` need a LiteLLM provider prefix.
# Proxy-exposed names (e.g. ``gemini-3-flash-preview``) must stay unchanged for
# ``/v1/chat/completions`` + ``custom_llm_provider=openai``.
_GEMINI_VERSIONED_BARE_ID = re.compile(r"^gemini-\d+\.\d+")


class Settings(BaseSettings):
    """Runtime configuration loaded from repo `.env` (and optional `backend/.env`)."""

    model_config = SettingsConfigDict(
        env_file=(
            str(_REPO_ROOT / ".env"),
            str(_REPO_ROOT / "backend" / ".env"),
        ),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = Field(
        description="Async PostgreSQL URL for asyncpg (postgresql://...)",
    )
    google_api_key: str = Field(
        default="",
        validation_alias=AliasChoices("GOOGLE_API_KEY", "google_api_key"),
        description="Google AI Studio API key; used in Phase 4+ (ADK / google-genai).",
    )
    google_genai_use_vertexai: bool = Field(
        default=False,
        validation_alias=AliasChoices(
            "GOOGLE_GENAI_USE_VERTEXAI",
            "google_genai_use_vertexai",
        ),
        description="false = AI Studio, true = Vertex AI",
    )
    gemini_model: str = Field(
        default="gemini-2.0-flash",
        validation_alias=AliasChoices("GEMINI_MODEL", "gemini_model"),
        description="Gemini model id for ADK / google-genai (from env).",
    )
    litellm_base_url: str = Field(
        default="",
        validation_alias=AliasChoices("LITELLM_BASE_URL", "litellm_base_url"),
        description=(
            "LiteLLM OpenAI-compatible base URL (e.g. http://127.0.0.1:4000/v1)."
        ),
    )
    litellm_api_key: str = Field(
        default="",
        validation_alias=AliasChoices("LITELLM_API_KEY", "litellm_api_key"),
        description=(
            "LiteLLM proxy key (master or virtual). Google key stays on LiteLLM only."
        ),
    )
    llm_model: str = Field(
        default="",
        validation_alias=AliasChoices("LLM_MODEL", "llm_model"),
        description="Model id routed by LiteLLM (e.g. gemini/gemini-2.0-flash).",
    )
    pricing_policy_dir: Path = Field(
        default=Path("./config"),
        description="Policy JSON directory; relative paths resolve under backend/.",
    )

    @field_validator("pricing_policy_dir", mode="before")
    @classmethod
    def _resolve_pricing_policy_dir(cls, value: Path | str) -> Path:
        """Anchor relative policy paths to `backend/` so cwd does not matter."""
        path = Path(value)
        if path.is_absolute():
            return path.resolve()
        return (_BACKEND_ROOT / path).resolve()

    @model_validator(mode="after")
    def _normalize_litellm_gemini_model_id(self) -> Settings:
        """Map versioned bare Gemini ids to ``gemini/…`` for LiteLLM routing."""

        m = self.llm_model.strip()
        if m and "/" not in m and _GEMINI_VERSIONED_BARE_ID.match(m):
            object.__setattr__(self, "llm_model", f"gemini/{m}")
        return self


@lru_cache
def get_settings() -> Settings:
    """Return cached settings instance (suitable for FastAPI Depends)."""
    return Settings()
