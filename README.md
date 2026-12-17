# PFMSoft namespace project template

This repository is a starting point for Python projects that use namespace
packages. It provides a small working application alongside examples of
configuration, command-line interfaces, logging, and reusable utility snippets.
The package and command names are examples; adapt them and the project metadata
when creating a new project. Follow the
[new project setup checklist](dev/docs/project-setup.md) to make those changes.

The application package is `pfmsoft.example_project`, and the standalone CLI is
`example`. The project requires Python 3.15 or newer.

## Get started

Install the application and development dependencies with `uv`, then run the
CLI:

```shell
uv sync
uv run example --help
uv run example --version
```

The CLI includes two commands:

- `format-json` reads JSON from standard input or a file, validates and formats
  it, and writes to standard output or a file. It refuses to overwrite an
  existing destination unless `--overwrite` is given.
- `print-settings` prints the initialized settings object. It demonstrates how
  reusable commands receive settings from their host's Typer context.

For example, format JSON from a file and write the result to another file:

```shell
uv run example format-json --from input.json --to output.json
```

Or pipe input through the formatter:

```shell
echo '{"name":"example"}' | uv run example format-json
```

## Application configuration

Pass `--application-directory PATH` before the command to select the directory
for application data, logs, and user configuration:

```shell
uv run example --application-directory ./app-data format-json --from input.json
```

The application directory is selected in this order:

1. The `--application-directory` CLI option.
2. The `PFMSOFT_NAMESPACE_PROJECT_TEMPLATE_APPLICATION_DIRECTORY` process
   environment variable.
3. That variable in `.env`, then `.env.dev`, in the current working directory.
4. The platform-specific application directory default.

Process environment values take precedence over dotenv files; if both dotenv
files define the directory, `.env.dev` takes precedence. No other user settings
are read from the environment.

The user config is `config.toml` inside the selected application directory. On
first startup, the CLI creates that directory and copies the packaged
`default_config.toml` into it. The initial setting is:

```toml
log_level = "INFO"
```

Allowed values are `DEBUG`, `INFO`, `WARNING`, `ERROR`, and `CRITICAL`. The root
logger uses this level, while individual handlers also apply their own
thresholds. Malformed TOML, unknown keys, and invalid values stop startup with an
error; an existing user config is never replaced automatically.

### Settings convention

Application-specific settings, schemas, defaults, validation, and mapping to
runtime values belong in `settings.py`. The `ApplicationConfig` msgspec struct
defines the user-editable settings. Keep its defaults in sync with the packaged
`default_config.toml` when adding or changing settings.

Settings inspection and filesystem setup are separate:

- `get_settings()` resolves and validates settings without creating directories
  or files. It can be used to examine configuration before choosing whether to
  initialize the application.
- `initialize_settings(settings)` creates the application directory, copies the
  packaged default config if needed, reloads the effective settings, and creates
  the log directory. Call it before starting services that rely on those
  resources.

The standalone CLI performs both steps before configuring logging. An embedding
host owns its own initialization and logging setup when it uses the reusable
command app.

## Logging

`logging_config.setup_logging()` configures console and rotating file handlers,
using the configured root level. The default handlers write INFO-and-above
messages to the info log, WARNING-and-above to the warning log, and
CRITICAL-and-above to the console. Log files are stored under the application's
`logs` directory.

## User-Agent identity

`settings.py` defines `HOST_IDENTITY` from the package's name, version, and URL,
then builds `USER_AGENT` with the reusable User-Agent snippet. This example app
does not make HTTP requests. Projects that do can use `USER_AGENT` as a request
header or pass `HOST_IDENTITY` to `build_user_agent()` to compose an
application-to-dependency identity chain. The primary application identity comes
first.

## Reusable snippets

The modules in `snippets/` demonstrate reusable TOML file lifecycle and
User-Agent composition helpers. They include source and version metadata because
their authoritative implementations live elsewhere. Application code should
reuse these helpers while keeping its own schema and policy in application
modules. Ask before changing snippet code; proposed enhancements can be
discussed separately.

## Development

Run the test suite and code checks with:

```shell
uv run pytest
uv run ruff check
uv run ruff format --check
```

The tests cover the CLI, settings inspection and initialization, logging,
User-Agent composition, and TOML snippet behavior.
