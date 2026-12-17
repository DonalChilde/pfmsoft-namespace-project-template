"""Tests for the settings inspection command."""

from pathlib import Path
from unittest.mock import Mock

import pytest
from typer.testing import CliRunner

from pfmsoft.example_project.cli import app, main_typer
from pfmsoft.example_project.settings import SETTINGS_KEY, ApplicationSettings

runner = CliRunner()


def test_print_settings_uses_embedded_host_context(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Print the host's settings representation without initializing the app."""
    settings = ApplicationSettings(
        application_directory=tmp_path,
        logging_directory=tmp_path / "logs",
        log_level="DEBUG",
    )
    get_settings_mock = Mock()
    setup_logging = Mock()
    monkeypatch.setattr(main_typer, "get_settings", get_settings_mock)
    monkeypatch.setattr(main_typer, "setup_logging", setup_logging)

    result = runner.invoke(app, ["print-settings"], obj={SETTINGS_KEY: settings})

    assert result.exit_code == 0
    assert result.stdout == f"{settings}\n"
    assert result.stderr == ""
    get_settings_mock.assert_not_called()
    setup_logging.assert_not_called()


@pytest.mark.parametrize("context", [None, {}, {SETTINGS_KEY: "not settings"}])
def test_print_settings_rejects_missing_or_invalid_context(context: object) -> None:
    """Report a host configuration error instead of printing invalid settings."""
    result = runner.invoke(app, ["print-settings"], obj=context)

    assert result.exit_code != 0
    assert result.stdout == ""
    assert (
        "Application settings are missing or invalid in CLI context." in result.stderr
    )


def test_print_settings_uses_standalone_application_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Print settings initialized by the standalone root callback."""
    setup_logging = Mock()
    monkeypatch.setattr(main_typer, "setup_logging", setup_logging)
    directory = tmp_path / "app"

    result = runner.invoke(
        main_typer.app, ["--application-directory", str(directory), "print-settings"]
    )

    settings = ApplicationSettings(
        application_directory=directory,
        logging_directory=directory / "logs",
        log_level="INFO",
    )
    assert result.exit_code == 0
    assert result.stdout == f"{settings}\n"
    assert result.stderr == ""
    setup_logging.assert_called_once_with(log_dir=directory / "logs", log_level="INFO")
