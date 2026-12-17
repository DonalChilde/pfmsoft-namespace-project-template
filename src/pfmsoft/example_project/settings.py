"""Application settings and user configuration."""

import os
import tomllib
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path
from typing import Any, Literal
from uuid import NAMESPACE_DNS, uuid5

import msgspec
from dotenv import dotenv_values
from typer import get_app_dir

from pfmsoft.example_project import (
    __app_name__,
    __url__,
    __version__,
)
from pfmsoft.example_project.snippets.toml_config import (
    initialize_config,
    load_config,
)
from pfmsoft.example_project.snippets.user_agent import HostIdentity, build_user_agent

# Typical application settings
HOST_IDENTITY: HostIdentity = {
    "product_name": __app_name__,
    "version": __version__,
    "contact": __url__,
}
USER_AGENT = build_user_agent([HOST_IDENTITY])
APP_DOMAIN = f"{__app_name__}"
APP_NAMESPACE = uuid5(NAMESPACE_DNS, __app_name__)
ENV_PREFIX = __app_name__.replace(".", "_").replace("-", "_").upper() + "_"
SETTINGS_KEY = ENV_PREFIX + "SETTINGS"
APPLICATION_DIRECTORY_ENV = ENV_PREFIX + "APPLICATION_DIRECTORY"
CONFIG_FILENAME = "config.toml"
DEFAULT_CONFIG_RESOURCE = "default_config.toml"

type LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]


class SettingsError(ValueError):
    """Report an invalid or inaccessible application configuration."""


class ApplicationConfig(
    msgspec.Struct,
    frozen=True,
    kw_only=True,
    forbid_unknown_fields=True,
):
    """User-editable application configuration loaded from ``config.toml``."""

    log_level: LogLevel = "INFO"


@dataclass(slots=True, frozen=True)
class ApplicationSettings:
    """Resolved runtime settings consumed by _example_project_."""

    application_directory: Path
    """The directory where the application stores its data and configuration."""
    logging_directory: Path
    """The directory where the application stores its log files."""
    log_level: LogLevel
    """The root logging level for the application."""


def get_settings(
    application_directory: Path | None = None,
) -> ApplicationSettings:
    """Resolve and validate runtime settings without modifying the filesystem.

    The application directory is selected from the explicit argument, the
    ``<APP_NAME>_APPLICATION_DIRECTORY`` environment value, or the platform
    default, in that order. Dotenv files are consulted for that one environment
    value only. User configuration is read from ``config.toml`` in the selected
    application directory. A missing file is represented by the packaged default.

    Args:
        application_directory: Optional explicit application directory. This
            takes precedence over dotenv and process environment values.

    Returns:
        Validated runtime settings with no filesystem mutations.

    Raises:
        SettingsError: If the application directory or configuration cannot be
            read, parsed, or validated.
    """
    selected_directory = application_directory or _get_application_directory()
    resolved_directory = _resolve_application_directory(selected_directory)
    config = _load_application_config(resolved_directory / CONFIG_FILENAME)

    return ApplicationSettings(
        application_directory=resolved_directory,
        logging_directory=resolved_directory / "logs",
        log_level=config.log_level,
    )


def initialize_settings(settings: ApplicationSettings) -> ApplicationSettings:
    """Create application resources and return reloaded runtime settings.

    Args:
        settings: Settings previously resolved by :func:`get_settings`.

    Returns:
        Validated runtime settings reloaded after filesystem initialization.

    Raises:
        SettingsError: If required directories or the configuration file cannot
            be created, or if the resulting configuration is invalid.
    """
    try:
        settings.application_directory.mkdir(parents=True, exist_ok=True)
    except OSError as error:
        raise SettingsError(
            f"Unable to create application directory "
            f"'{settings.application_directory}': {error}"
        ) from error

    config_path = settings.application_directory / CONFIG_FILENAME
    if not config_path.exists():
        default_content, _ = _load_default_config()
        try:
            initialize_config(config_path, default_content)
        except OSError as error:
            raise SettingsError(
                f"Unable to initialize configuration file '{config_path}': {error}"
            ) from error

    initialized_settings = get_settings(settings.application_directory)
    try:
        initialized_settings.logging_directory.mkdir(parents=True, exist_ok=True)
    except OSError as error:
        raise SettingsError(
            f"Unable to create logging directory "
            f"'{initialized_settings.logging_directory}': {error}"
        ) from error
    return initialized_settings


def _get_application_directory() -> Path:
    """Resolve the application directory from the process or dotenv files."""
    environment_value = os.environ.get(APPLICATION_DIRECTORY_ENV)
    if environment_value is not None:
        return Path(environment_value)

    dotenv_configuration: dict[str, str | None] = {}
    for dotenv_path in (Path(".env"), Path(".env.dev")):
        if dotenv_path.is_file():
            dotenv_configuration.update(
                dotenv_values(dotenv_path=dotenv_path, encoding="utf-8")
            )

    dotenv_value = dotenv_configuration.get(APPLICATION_DIRECTORY_ENV)
    if dotenv_value is not None:
        return Path(dotenv_value)
    return Path(get_app_dir(__app_name__))


def _resolve_application_directory(application_directory: Path) -> Path:
    """Resolve the selected directory and validate an existing path."""
    resolved_directory = application_directory.expanduser().resolve()
    if resolved_directory.exists() and not resolved_directory.is_dir():
        raise SettingsError(
            f"Application directory '{resolved_directory}' exists but is not a "
            "directory."
        )
    return resolved_directory


def _load_application_config(config_path: Path) -> ApplicationConfig:
    """Load existing TOML configuration or the packaged default."""
    if not config_path.exists():
        _, config = _load_default_config()
        return config

    try:
        return load_config(config_path, _validate_config)
    except tomllib.TOMLDecodeError as error:
        raise SettingsError(
            f"Unable to parse configuration file '{config_path}': {error}"
        ) from error
    except msgspec.ValidationError as error:
        raise SettingsError(
            f"Invalid configuration in '{config_path}': {error}"
        ) from error
    except OSError as error:
        raise SettingsError(
            f"Unable to read configuration file '{config_path}': {error}"
        ) from error


def _load_default_config() -> tuple[str, ApplicationConfig]:
    """Read and validate the packaged default configuration."""
    try:
        content = (
            files("pfmsoft.example_project")
            .joinpath(DEFAULT_CONFIG_RESOURCE)
            .read_text(encoding="utf-8")
        )
        return content, _validate_config(tomllib.loads(content))
    except (
        OSError,
        UnicodeError,
        tomllib.TOMLDecodeError,
        msgspec.ValidationError,
    ) as error:
        raise SettingsError(
            f"Unable to load default configuration '{DEFAULT_CONFIG_RESOURCE}': {error}"
        ) from error


def _validate_config(raw_config: dict[str, Any]) -> ApplicationConfig:
    """Validate parsed TOML data against the application configuration schema."""
    return msgspec.convert(raw_config, type=ApplicationConfig, strict=True)
