import logging
from pathlib import Path

import pytest
from pydantic import ValidationError

from resume_agent.config.settings import Settings, get_settings
from resume_agent.utils.logger import get_logger


def test_settings_defaults_and_paths() -> None:
    get_settings.cache_clear()
    settings = Settings(_env_file=None)  # Ignore local .env for deterministic test
    assert settings.app_env == "development"
    assert settings.latex_compiler == "pdflatex"
    assert settings.latex_timeout_seconds == 15
    assert settings.templates_dir == settings.project_root / "templates" / "latex"


def test_settings_rejects_invalid_timeout() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, latex_timeout_seconds=1)  # Below ge=5


def test_logger_does_not_duplicate_handlers(tmp_path: Path) -> None:
    log_path = tmp_path / "test.log"
    logger_name = "resume_agent.test_unique"

    log1 = get_logger(logger_name, level="DEBUG", log_file=log_path)
    handler_count = len(log1.handlers)

    log2 = get_logger(logger_name, level="DEBUG", log_file=log_path)
    assert log1 is log2
    assert len(log2.handlers) == handler_count
    assert logging.getLogger(logger_name).level == logging.DEBUG