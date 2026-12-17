"""Tests for the standalone CLI initialization."""

from pathlib import Path
from unittest.mock import Mock

import pytest
from typer.testing import CliRunner

from pfmsoft.example_project.cli import main_typer
from pfmsoft.example_project.settings import (
    ENV_PREFIX,
    ApplicationSettings,
    get_settings,
)

runner = CliRunner()


@pytest.mark.parametrize("args", [["--version"], ["--version", "format-json"]])
def test_version_exits_without_initialization(
    monkeypatch: pytest.MonkeyPatch, args: list[str]
) -> None:
    """Print the version without initializing settings or logging."""
    get_settings_mock = Mock()
    setup_logging = Mock()
    monkeypatch.setattr(main_typer, "get_settings", get_settings_mock)
    monkeypatch.setattr(main_typer, "setup_logging", setup_logging)

    result = runner.invoke(main_typer.app, args)

    assert result.exit_code == 0
    assert result.stdout == (f"{main_typer.__app_name__} {main_typer.__version__}\n")
    assert result.stderr == ""
    get_settings_mock.assert_not_called()
    setup_logging.assert_not_called()


@pytest.mark.parametrize("use_option", [False, True])
def test_application_directory_initializes_settings_and_logging(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, use_option: bool
) -> None:
    """Use the option in preference to environment settings before logging starts."""
    environment_directory = tmp_path / "environment"
    option_directory = tmp_path / "option"
    monkeypatch.setenv(f"{ENV_PREFIX}APPLICATION_DIRECTORY", str(environment_directory))
    setup_logging = Mock()
    monkeypatch.setattr(main_typer, "setup_logging", setup_logging)
    observed_settings: list[ApplicationSettings] = []

    def capture_settings(
        application_directory: Path | None = None,
    ) -> ApplicationSettings:
        """Record settings produced during CLI initialization."""
        settings = get_settings(application_directory)
        observed_settings.append(settings)
        return settings

    monkeypatch.setattr(main_typer, "get_settings", capture_settings)
    args = ["format-json"]
    if use_option:
        args = ["--application-directory", str(option_directory), *args]

    result = runner.invoke(main_typer.app, args, input="{}")

    expected_directory = option_directory if use_option else environment_directory
    assert result.exit_code == 0, result.output
    assert result.stdout == "{}\n"
    assert len(observed_settings) == 1
    assert observed_settings[0].application_directory == expected_directory
    assert observed_settings[0].logging_directory == expected_directory / "logs"
    assert (expected_directory / "logs").is_dir()
    setup_logging.assert_called_once_with(
        log_dir=expected_directory / "logs", log_level="INFO"
    )


def test_application_directory_rejects_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Reject an existing file before initializing settings or logging."""
    directory = tmp_path / "not-a-directory"
    directory.write_text("unchanged", encoding="utf-8")
    setup_logging = Mock()
    monkeypatch.setattr(main_typer, "setup_logging", setup_logging)

    result = runner.invoke(
        main_typer.app,
        ["--application-directory", str(directory), "format-json"],
        input="{}",
    )

    assert result.exit_code != 0
    assert "is a file" in result.stderr.lower()
    assert "No such option" not in result.stderr
    assert directory.read_text(encoding="utf-8") == "unchanged"
    setup_logging.assert_not_called()


def test_configured_log_level_initializes_logging(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Pass the TOML-configured logging level into logging initialization."""
    directory = tmp_path / "application"
    directory.mkdir()
    (directory / "config.toml").write_text('log_level = "DEBUG"\n', encoding="utf-8")
    setup_logging = Mock()
    monkeypatch.setattr(main_typer, "setup_logging", setup_logging)

    result = runner.invoke(
        main_typer.app,
        ["--application-directory", str(directory), "format-json"],
        input="{}",
    )

    assert result.exit_code == 0, result.output
    setup_logging.assert_called_once_with(log_dir=directory / "logs", log_level="DEBUG")


def test_invalid_config_reports_cli_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Report invalid user configuration without initializing logging."""
    directory = tmp_path / "application"
    directory.mkdir()
    config_content = 'log_level = "TRACE"\n'
    (directory / "config.toml").write_text(config_content, encoding="utf-8")
    setup_logging = Mock()
    monkeypatch.setattr(main_typer, "setup_logging", setup_logging)

    result = runner.invoke(
        main_typer.app,
        ["--application-directory", str(directory), "format-json"],
        input="{}",
    )

    assert result.exit_code == 1
    assert "Unable to initialize application settings" in result.stderr
    assert "Invalid configuration" in result.stderr
    assert (directory / "config.toml").read_text(encoding="utf-8") == config_content
    setup_logging.assert_not_called()
