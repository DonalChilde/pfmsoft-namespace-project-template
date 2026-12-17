"""Reusable command-line application for _example_project_."""

import typer

from namespace.example_project.cli.format_json import app as format_json_app
from namespace.example_project.cli.print_settings import app as print_settings_app

app = typer.Typer(
    help="Commands for the example project.",
    no_args_is_help=True,
)
app.add_typer(format_json_app)
app.add_typer(print_settings_app)
