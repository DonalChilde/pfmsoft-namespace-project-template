"""Tests for the example_project namespace package."""

from namespace.example_project.main import main


def test_successful_example() -> None:
    """Verify that the example entry point returns its expected message."""
    # main returns "Hello from namespace.example_project.main()!"

    assert main() == "Hello from namespace.example_project.main()!"
