"""Tests for application settings and user configuration."""

from pathlib import Path

import pytest

from pfmsoft.example_project.settings import (
    ENV_PREFIX,
    SettingsError,
    get_settings,
    initialize_settings,
)


def test_get_settings_returns_defaults_without_creating_files(tmp_path: Path) -> None:
    """Inspect default settings without mutating the filesystem."""
    application_directory = tmp_path / "application"

    settings = get_settings(application_directory)

    assert settings.application_directory == application_directory
    assert settings.logging_directory == application_directory / "logs"
    assert settings.log_level == "INFO"
    assert not application_directory.exists()


def test_initialize_settings_creates_application_files(tmp_path: Path) -> None:
    """Create config and runtime directories from inspected settings."""
    application_directory = tmp_path / "application"
    inspected_settings = get_settings(application_directory)

    initialized_settings = initialize_settings(inspected_settings)

    assert initialized_settings == inspected_settings
    assert (application_directory / "config.toml").read_text(
        encoding="utf-8"
    ) == 'log_level = "INFO"\n'
    assert initialized_settings.logging_directory.is_dir()


def test_initialize_settings_reloads_existing_config(tmp_path: Path) -> None:
    """Return authoritative config values when initialization is complete."""
    inspected_settings = get_settings(tmp_path)
    (tmp_path / "config.toml").write_text('log_level = "DEBUG"\n', encoding="utf-8")

    initialized_settings = initialize_settings(inspected_settings)

    assert initialized_settings.log_level == "DEBUG"
    assert initialized_settings.logging_directory.is_dir()


def test_initialize_settings_preserves_inspected_config(tmp_path: Path) -> None:
    """Do not replace a config file with the in-memory default."""
    config_content = '# User setting.\nlog_level = "WARNING"\n'
    config_path = tmp_path / "config.toml"
    config_path.write_text(config_content, encoding="utf-8")
    inspected_settings = get_settings(tmp_path)

    initialized_settings = initialize_settings(inspected_settings)

    assert initialized_settings.log_level == "WARNING"
    assert config_path.read_text(encoding="utf-8") == config_content


def test_get_settings_loads_existing_config_without_replacing_it(
    tmp_path: Path,
) -> None:
    """Validate and preserve an existing user configuration file."""
    config_content = '# Keep this comment.\nlog_level = "DEBUG"\n'
    (tmp_path / "config.toml").write_text(config_content, encoding="utf-8")

    settings = get_settings(tmp_path)

    assert settings.log_level == "DEBUG"
    assert (tmp_path / "config.toml").read_text(encoding="utf-8") == config_content


def test_get_settings_loads_application_directory_from_dotenv(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Use python-dotenv data only to resolve the application directory."""
    application_directory = tmp_path / "from-dotenv"
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv(f"{ENV_PREFIX}APPLICATION_DIRECTORY", raising=False)
    (tmp_path / ".env").write_text(
        f'{ENV_PREFIX}APPLICATION_DIRECTORY = "{application_directory}"\n'
        f'{ENV_PREFIX}LOG_LEVEL = "DEBUG"\n',
        encoding="utf-8",
    )

    settings = get_settings()

    assert settings.application_directory == application_directory
    assert settings.log_level == "INFO"


def test_environment_only_overrides_application_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ignore environment variables other than the application directory."""
    application_directory = tmp_path / "application"
    monkeypatch.setenv(f"{ENV_PREFIX}APPLICATION_DIRECTORY", str(application_directory))
    monkeypatch.setenv(f"{ENV_PREFIX}LOG_LEVEL", "DEBUG")

    settings = get_settings()

    assert settings.application_directory == application_directory
    assert settings.log_level == "INFO"


def test_environment_value_overrides_dotenv_application_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Prefer the process environment over the dotenv application directory."""
    dotenv_directory = tmp_path / "dotenv"
    environment_directory = tmp_path / "environment"
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".env").write_text(
        f'{ENV_PREFIX}APPLICATION_DIRECTORY = "{dotenv_directory}"\n',
        encoding="utf-8",
    )
    monkeypatch.setenv(f"{ENV_PREFIX}APPLICATION_DIRECTORY", str(environment_directory))

    settings = get_settings()

    assert settings.application_directory == environment_directory
    assert not dotenv_directory.exists()


def test_explicit_application_directory_overrides_environment(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Prefer a runtime directory over its environment equivalent."""
    environment_directory = tmp_path / "environment"
    explicit_directory = tmp_path / "explicit"
    monkeypatch.setenv(f"{ENV_PREFIX}APPLICATION_DIRECTORY", str(environment_directory))

    settings = get_settings(explicit_directory)

    assert settings.application_directory == explicit_directory
    assert not environment_directory.exists()


@pytest.mark.parametrize("invalid_level", ["TRACE", "info", ""])
def test_get_settings_rejects_invalid_log_level(
    tmp_path: Path, invalid_level: str
) -> None:
    """Report invalid configured logging levels without replacing the file."""
    config_content = f'log_level = "{invalid_level}"\n'
    config_path = tmp_path / "config.toml"
    config_path.write_text(config_content, encoding="utf-8")

    with pytest.raises(SettingsError, match="Invalid configuration"):
        get_settings(tmp_path)

    assert config_path.read_text(encoding="utf-8") == config_content


def test_get_settings_rejects_unknown_config_keys(tmp_path: Path) -> None:
    """Reject unknown keys so misspelled settings are visible to users."""
    config_content = 'log_level = "INFO"\nlog_leevl = "DEBUG"\n'
    (tmp_path / "config.toml").write_text(config_content, encoding="utf-8")

    with pytest.raises(SettingsError, match="Invalid configuration"):
        get_settings(tmp_path)


def test_get_settings_rejects_malformed_toml(tmp_path: Path) -> None:
    """Report malformed TOML without replacing the user's file."""
    config_content = 'log_level = "INFO\n'
    config_path = tmp_path / "config.toml"
    config_path.write_text(config_content, encoding="utf-8")

    with pytest.raises(SettingsError, match="Unable to parse configuration"):
        get_settings(tmp_path)

    assert config_path.read_text(encoding="utf-8") == config_content
