"""Application settings loaded from environment variables and backend/.env.

No API keys are hardcoded; when LLM keys are omitted VELTRIX runs in explicit
deterministic fallback mode.
"""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import BaseModel, Field


def _load_dotenv_file() -> None:
    """Load backend/.env into os.environ without overriding existing env vars."""
    env_path = Path(__file__).resolve().parents[2] / ".env"
    if not env_path.is_file():
        return
    try:
        from dotenv import load_dotenv

        load_dotenv(env_path, override=False)
        return
    except ImportError:
        pass
    # Safe stdlib fallback if python-dotenv isn't installed yet
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))


_load_dotenv_file()


def _parse_origins(raw: str) -> List[str]:
    defaults = ["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:3000"]
    items = [origin.strip() for origin in raw.split(",") if origin.strip()]
    return items or defaults


class Settings(BaseModel):
    app_name: str = "VELTRIX Career Intelligence API"
    version: str = "1.0.0"
    env: str = Field(default_factory=lambda: os.getenv("VELTRIX_ENV", "development"))
    secret_key: str = Field(
        default_factory=lambda: os.getenv(
            "VELTRIX_SECRET_KEY", "dev-only-change-in-production-veltrix-secret"
        )
    )
    algorithm: str = "HS256"
    access_token_expire_minutes: int = Field(
        default_factory=lambda: int(os.getenv("VELTRIX_ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))
    )
    database_url: str = Field(
        default_factory=lambda: os.getenv("VELTRIX_DB_URL", "sqlite:///./data/veltrix.db")
    )
    cors_origins: List[str] = Field(
        default_factory=lambda: _parse_origins(os.getenv("VELTRIX_CORS_ORIGINS", ""))
    )
    max_upload_mb: int = Field(
        default_factory=lambda: int(os.getenv("VELTRIX_MAX_UPLOAD_MB", "5"))
    )
    upload_dir: str = Field(
        default_factory=lambda: os.getenv("VELTRIX_UPLOAD_DIR", "./data/uploads")
    )

    # Optional configurable LLM provider
    llm_provider: str = Field(
        default_factory=lambda: os.getenv("LLM_PROVIDER", "none").strip().lower()
    )
    openai_api_key: str = Field(default_factory=lambda: os.getenv("OPENAI_API_KEY", "").strip())
    openai_model: str = Field(
        default_factory=lambda: os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
    )
    gemini_api_key: str = Field(default_factory=lambda: os.getenv("GEMINI_API_KEY", "").strip())
    gemini_model: str = Field(
        default_factory=lambda: os.getenv("GEMINI_MODEL", "gemini-2.0-flash").strip()
    )

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024

    @property
    def ai_mode(self) -> str:
        """Return explicit active mode string for transparency in API & UI."""
        if self.llm_provider == "openai" and self.openai_api_key:
            return f"llm:openai ({self.openai_model})"
        if self.llm_provider == "gemini" and self.gemini_api_key:
            return f"llm:gemini ({self.gemini_model})"
        return "deterministic_fallback"


@lru_cache
def get_settings() -> Settings:
    return Settings()
