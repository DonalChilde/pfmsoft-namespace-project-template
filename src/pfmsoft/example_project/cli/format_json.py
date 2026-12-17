"""JSON formatting command."""

import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Annotated, Never

import typer

app = typer.Typer(no_args_is_help=True)


@app.command(name="format-json")
def format_json(
    ctx: typer.Context,
    source: Annotated[
        Path,
        typer.Option(
            "--from",
            file_okay=True,
            dir_okay=False,
            help="JSON source file, or '-' for standard input.",
        ),
    ] = Path("-"),
    destination: Annotated[
        Path,
        typer.Option(
            "--to",
            file_okay=True,
            dir_okay=False,
            help="Destination file, or '-' for standard output.",
        ),
    ] = Path("-"),
    indent: Annotated[
        int,
        typer.Option(
            "--indent",
            min=-1,
            help="Indent width; use 0 or less for compact JSON.",
        ),
    ] = 2,
    overwrite: Annotated[
        bool,
        typer.Option(
            "--overwrite",
            help="Replace an existing destination file.",
        ),
    ] = False,
) -> None:
    """Read JSON, validate it, and write consistently formatted JSON."""
    source = source.expanduser()
    destination = destination.expanduser()
    _validate_destination(destination, overwrite=overwrite)

    try:
        raw_json = _read_json(source)
    except OSError as exc:
        _fail(f"Could not read '{source}': {exc.strerror or exc}")
    except UnicodeError as exc:
        _fail(f"Could not decode '{source}' as UTF-8: {exc}")

    try:
        value = json.loads(raw_json, parse_constant=_reject_nonfinite)
    except (json.JSONDecodeError, ValueError) as exc:
        _fail(f"Invalid JSON: {exc}")

    formatted_json = _serialize_json(value, indent=indent)
    try:
        _write_json(destination, formatted_json, overwrite=overwrite)
    except FileExistsError:
        _fail(
            f"Destination '{destination}' already exists; pass --overwrite to replace it."
        )
    except OSError as exc:
        _fail(f"Could not write '{destination}': {exc.strerror or exc}")


def _read_json(source: Path) -> str:
    """Read JSON text from a file or standard input."""
    if source == Path("-"):
        return sys.stdin.read()
    return source.read_text(encoding="utf-8")


def _validate_destination(destination: Path, *, overwrite: bool) -> None:
    """Validate a file destination before parsing the input."""
    if destination == Path("-"):
        return
    if destination.exists() and not overwrite:
        _fail(
            f"Destination '{destination}' already exists; pass --overwrite to replace it."
        )
    if destination.exists() and not destination.is_file():
        _fail(f"Destination '{destination}' is not a file.")
    if not destination.parent.exists():
        _fail(f"Destination directory '{destination.parent}' does not exist.")


def _serialize_json(value: object, *, indent: int) -> str:
    """Serialize a decoded JSON value with a trailing newline."""
    if indent <= 0:
        return json.dumps(value, separators=(",", ":")) + "\n"
    return json.dumps(value, indent=indent) + "\n"


def _write_json(destination: Path, value: str, *, overwrite: bool) -> None:
    """Write JSON to standard output or atomically to a file."""
    if destination == Path("-"):
        sys.stdout.write(value)
        return

    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            "w",
            encoding="utf-8",
            dir=destination.parent,
            prefix=f".{destination.name}.",
            delete=False,
        ) as temporary_file:
            temporary_file.write(value)
            temporary_path = Path(temporary_file.name)

        if overwrite:
            os.replace(temporary_path, destination)
        else:
            os.link(temporary_path, destination)
        temporary_path.unlink(missing_ok=True)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def _reject_nonfinite(value: str) -> Never:
    """Reject JavaScript constants that are not valid JSON."""
    raise ValueError(f"{value} is not permitted")


def _fail(message: str) -> Never:
    """Report an expected command failure on standard error."""
    typer.echo(message, err=True)
    raise typer.Exit(code=1)
