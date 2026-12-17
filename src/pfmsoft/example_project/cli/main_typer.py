"""Standalone command-line entry point."""

import logging
from pathlib import Path
from typing import Annotated

import typer

from pfmsoft.example_project import __app_name__, __version__
from pfmsoft.example_project.cli import app as main_app
from pfmsoft.example_project.logging_config import setup_logging
from pfmsoft.example_project.settings import (
    SETTINGS_KEY,
    SettingsError,
    get_settings,
    initialize_settings,
)

logger = logging.getLogger(__name__)


def _show_version(value: bool) -> None:
    """Print the version and exit before application initialization."""
    if value:
        typer.echo(f"{__app_name__} {__version__}")
        raise typer.Exit()


def default_options(
    ctx: typer.Context,
    application_directory: Annotated[
        Path | None,
        typer.Option(
            "--application-directory",
            file_okay=False,
            help="Application data and log directory (created if needed).",
        ),
    ] = None,
    version: Annotated[
        bool,
        typer.Option(
            "--version",
            callback=_show_version,
            is_eager=True,
            help="Show the version and exit.",
        ),
    ] = False,
) -> None:
    """Initialize standalone logging and provide settings in Typer context.

    Subcommands receive an object keyed by `SETTINGS_KEY`. The reusable app
    does not call this callback, so an embedding host retains ownership of its
    own context and logging configuration.
    """
    try:
        settings = get_settings(application_directory=application_directory)
        settings = initialize_settings(settings)
    except SettingsError as error:
        typer.echo(f"Unable to initialize application settings: {error}", err=True)
        raise typer.Exit(code=1) from error
    setup_logging(
        log_dir=settings.logging_directory,
        log_level=settings.log_level,
    )
    logger.info("Starting %s v%s", __app_name__, __version__)
    ctx.obj = {SETTINGS_KEY: settings}


app = typer.Typer(
    no_args_is_help=True,
    callback=default_options,
    help="Example project commands.",
)
app.add_typer(main_app)
