"""Tests for the JSON formatting command."""

from pathlib import Path

from typer.testing import CliRunner

from namespace.example_project.cli import app

runner = CliRunner()


def test_format_json_reads_stdin_and_writes_stdout() -> None:
    """Format JSON piped through standard input and output."""
    result = runner.invoke(
        app, ["format-json"], input='{"name":"example","items":[1,2]}'
    )

    assert result.exit_code == 0
    assert result.stdout == (
        '{\n  "name": "example",\n  "items": [\n    1,\n    2\n  ]\n}\n'
    )


def test_format_json_reads_and_writes_files(tmp_path: Path) -> None:
    """Format JSON read from one file into another file."""
    source = tmp_path / "input.json"
    destination = tmp_path / "output.json"
    source.write_text('{"value":true}', encoding="utf-8")

    result = runner.invoke(
        app,
        ["format-json", "--from", str(source), "--to", str(destination)],
    )

    assert result.exit_code == 0
    assert result.stdout == ""
    assert destination.read_text(encoding="utf-8") == '{\n  "value": true\n}\n'


def test_format_json_refuses_to_overwrite_without_flag(tmp_path: Path) -> None:
    """Leave an existing destination unchanged unless overwrite is requested."""
    source = tmp_path / "input.json"
    destination = tmp_path / "output.json"
    source.write_text('{"value":true}', encoding="utf-8")
    destination.write_text("existing", encoding="utf-8")

    result = runner.invoke(
        app,
        ["format-json", "--from", str(source), "--to", str(destination)],
    )

    assert result.exit_code != 0
    assert "already exists" in result.stderr
    assert destination.read_text(encoding="utf-8") == "existing"


def test_format_json_can_overwrite_compactly(tmp_path: Path) -> None:
    """Overwrite a destination with compact JSON when indentation is zero."""
    source = tmp_path / "input.json"
    destination = tmp_path / "output.json"
    source.write_text('{"value": true}', encoding="utf-8")
    destination.write_text("existing", encoding="utf-8")

    result = runner.invoke(
        app,
        [
            "format-json",
            "--from",
            str(source),
            "--to",
            str(destination),
            "--indent",
            "0",
            "--overwrite",
        ],
    )

    assert result.exit_code == 0
    assert destination.read_text(encoding="utf-8") == '{"value":true}\n'


def test_format_json_reports_invalid_json() -> None:
    """Report malformed JSON on stderr without writing a result."""
    result = runner.invoke(app, ["format-json"], input="{invalid")

    assert result.exit_code != 0
    assert result.stdout == ""
    assert "Invalid JSON" in result.stderr
