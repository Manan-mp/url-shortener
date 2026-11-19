from pathlib import Path

import pytest
from pydantic import ValidationError

from app.config import Environment, Settings


def write_env_file(path: Path, include_jwt: bool = True) -> None:
    lines = [
        "APP_ENV=development",
        "PORT=8000",
        "DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/config_test",
        "CORS_ORIGIN=http://localhost:3000",
        "LOG_LEVEL=debug",
    ]
    if include_jwt:
        lines.append("JWT_SECRET=fixture-secret-that-is-longer-than-thirty-two-characters")
    path.write_text("\n".join(lines) + "\n")


def clear_config_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("APP_ENV", "PORT", "DATABASE_URL", "JWT_SECRET", "CORS_ORIGIN", "LOG_LEVEL"):
        monkeypatch.delenv(name, raising=False)


def test_process_environment_overrides_env_file(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    clear_config_environment(monkeypatch)
    env_file = tmp_path / "settings.env"
    write_env_file(env_file)
    monkeypatch.setenv("APP_ENV", "production")

    settings = Settings(_env_file=env_file)

    assert settings.app_env is Environment.production


def test_missing_jwt_secret_is_rejected(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    clear_config_environment(monkeypatch)
    env_file = tmp_path / "settings.env"
    write_env_file(env_file, include_jwt=False)

    with pytest.raises(ValidationError, match="jwt_secret"):
        Settings(_env_file=env_file)
