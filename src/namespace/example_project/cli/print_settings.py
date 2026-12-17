"""Example command that reads runtime settings from the host's CLI context.

The standalone entry point supplies settings in ``ctx.obj[SETTINGS_KEY]``. An
embedding application must supply the same context object and remains responsible
for settings and logging initialization.
"""

import typer

from namespace.example_project.cli.helpers import get_context_settings

app = typer.Typer(no_args_is_help=True)


@app.command(name="print-settings")
def print_settings(ctx: typer.Context) -> None:
    """Print the runtime settings representation to standard output.

    The output can be piped or redirected. Projects derived from this template
    should exclude sensitive values from the settings representation.
    """
    typer.echo(get_context_settings(ctx))
