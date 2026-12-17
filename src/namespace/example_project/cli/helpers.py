"""Shared helpers for commands in the reusable CLI app."""

from typing import Any, cast

import typer

from namespace.example_project.settings import SETTINGS_KEY, ApplicationSettings


def get_context_settings(ctx: typer.Context) -> ApplicationSettings:
    """Return the host-provided application settings from a Typer context.

    The standalone entry point or embedding host must supply a dictionary with
    an ``ApplicationSettings`` instance under ``SETTINGS_KEY``.

    Args:
        ctx: The current command's Typer context.

    Returns:
        The initialized settings object.

    Raises:
        typer.Exit: If the context does not contain valid application settings.
    """
    context = ctx.obj
    if isinstance(context, dict):
        typed_context = cast(dict[str, Any], context)
        settings: ApplicationSettings | None = typed_context.get(SETTINGS_KEY)
    else:
        settings = None
    if not isinstance(settings, ApplicationSettings):
        typer.echo(
            "Application settings are missing or invalid in CLI context.", err=True
        )
        raise typer.Exit(code=1)
    return settings
