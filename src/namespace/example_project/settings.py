"""Application settings for _example_project_."""

# FOO

from dataclasses import dataclass
from pathlib import Path
from uuid import NAMESPACE_DNS, uuid5

from pydantic_settings import BaseSettings, SettingsConfigDict
from typer import get_app_dir

from namespace.example_project import (
    __app_name__,
    __url__,
    __version__,
)

# Typical application settings
USER_AGENT = f"{__app_name__}/{__version__} ({__url__})"
APP_DOMAIN = f"{__app_name__}"
APP_NAMESPACE = uuid5(NAMESPACE_DNS, __app_name__)
ENV_PREFIX = __app_name__.replace(".", "_").replace("-", "_").upper() + "_"
SETTINGS_KEY = ENV_PREFIX + "SETTINGS"


@dataclass(slots=True)
class ApplicationSettings:
    """Runtime settings consumed by _example_project_."""

    application_directory: Path
    """The directory where the application stores its data and logs."""
    logging_directory: Path
    """The directory where the application stores its log files."""
    log_level: str
    """The logging level for the application."""


class ApplicationSettingsPydantic(BaseSettings):
    """Settings for the application loaded from environment variables and optional `.env` files.

    Values are read from environment variables prefixed with the application name,
    altered to uppercase and with non-alphanumeric characters replaced by underscores.
    Values are also read from `.env` or `.env.dev` when present.
    """

    model_config = SettingsConfigDict(
        env_prefix=ENV_PREFIX,
        env_file=(".env", ".env.dev"),
        env_file_encoding="utf-8",
    )

    application_directory: Path = Path(get_app_dir(__app_name__))


def get_settings(
    application_directory: Path | None = None,
) -> ApplicationSettings:
    """Build runtime settings from a Pydantic settings model or application directory.

    Args:
        application_directory (Path | None): Optional application directory path.
            If not provided, the default application directory is used.

    Returns:
        Runtime settings dataclass used by the application.

    Raises:
        ValueError: If the provided application directory exists but is not a directory.
    """
    if application_directory is None:
        # If the application directory is not provided, use the value from the Pydantic
        # settings model. This allows for environment variable overrides and .env file loading.
        application_directory = ApplicationSettingsPydantic().application_directory
    application_directory = application_directory.expanduser().resolve()
    if application_directory.exists() and not application_directory.is_dir():
        raise ValueError(
            f"Application directory '{application_directory}' exists but is not a directory."
        )
    settings = _initialize_settings(application_directory)
    return settings


def _initialize_settings(application_directory: Path) -> ApplicationSettings:
    """Build default runtime settings.

    Also ensures that the application directories exist.
    """
    settings = ApplicationSettings(
        application_directory=application_directory,
        logging_directory=application_directory / "logs",
        log_level="INFO",
    )
    # Ensure that the application directories exist.
    settings.application_directory.mkdir(parents=True, exist_ok=True)
    settings.logging_directory.mkdir(parents=True, exist_ok=True)
    return settings
