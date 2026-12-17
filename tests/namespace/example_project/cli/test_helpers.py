"""Tests for reusable CLI context helpers."""

from pathlib import Path

import click
import pytest
import typer

from namespace.example_project.cli.helpers import get_context_settings
from namespace.example_project.settings import SETTINGS_KEY, ApplicationSettings


def test_get_context_settings_returns_host_settings(tmp_path: Path) -> None:
    """Return the exact settings object supplied by the host."""
    settings = ApplicationSettings(
        application_directory=tmp_path,
        logging_directory=tmp_path / "logs",
        log_level="INFO",
    )
    ctx = typer.Context(click.Command("test"), obj={SETTINGS_KEY: settings})

    assert get_context_settings(ctx) is settings


@pytest.mark.parametrize(
    "context", [None, {}, {SETTINGS_KEY: "not settings"}, "invalid"]
)
def test_get_context_settings_rejects_invalid_context(
    context: object, capsys: pytest.CaptureFixture[str]
) -> None:
    """Report invalid host context rather than returning invalid settings."""
    ctx = typer.Context(click.Command("test"), obj=context)

    with pytest.raises(typer.Exit) as exc_info:
        get_context_settings(ctx)

    assert exc_info.value.exit_code == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "Application settings are missing or invalid in CLI context." in captured.err
