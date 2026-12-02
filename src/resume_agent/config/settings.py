from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


def _find_project_root() -> Path:
    """Resolve the repository root (3 levels up from config/settings.py)."""
    return Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """Application-wide, type-safe configuration loaded from environment / .env."""

    app_env: Literal["development", "staging", "production"] = "development"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"

    # Document / LaTeX settings
    latex_compiler: Literal["pdflatex", "tectonic"] = "pdflatex"
    latex_timeout_seconds: int = Field(default=15, ge=5, le=120)

    # API keys (optional in Phase 1; required in later phases)
    google_api_key: str = ""
    groq_api_key: str = ""
    github_token: str = ""

    # Paths
    project_root: Path = Field(default_factory=_find_project_root)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def templates_dir(self) -> Path:
        return self.project_root / "templates" / "latex"

    @property
    def data_dir(self) -> Path:
        return self.project_root / "data"

    @property
    def generated_dir(self) -> Path:
        return self.data_dir / "generated"


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance (call cache_clear() in tests if needed)."""
    return Settings()