# Application configuration

Pass `--application-directory PATH` before the command to select the directory
for application data, logs, and user configuration.

The standalone CLI resolves the application directory in this order:

1. `--application-directory PATH`
2. The `<APP_NAME>_APPLICATION_DIRECTORY` process environment value
3. The same value in `.env`, then `.env.dev`, in the current directory
4. The platform-specific application directory default

No other user-configurable values are read from the environment. Application
settings belong in `config.toml` in the selected application directory. The CLI
creates both the directory and a default config file when they do not exist.
Application code should call `get_settings()` to inspect and validate settings
without filesystem changes, then explicitly call `initialize_settings(settings)`
before starting application services. When no user config exists, both use the
packaged `default_config.toml` next to `settings.py`; initialization copies its
contents to the application directory.

```shell
example --application-directory ./app-data format-json --from input.json
```

The initial config demonstrates one user-configurable value:

```toml
log_level = "INFO"
```

Supported logging levels are `DEBUG`, `INFO`, `WARNING`, `ERROR`, and `CRITICAL`.
Invalid TOML, unknown keys, and invalid values stop initialization with an error;
the user's existing config is not replaced.

Projects derived from this template should keep reusable TOML file helpers in the
snippet module. App-specific schemas, defaults, validation, config-to-runtime
mapping, and the inspection/initialization boundary belong in `settings.py`.
Update the packaged default config and schema defaults together when adding or
changing settings.

Run `example --version` to display the installed version.

## User-Agent identity

`settings.py` defines `HOST_IDENTITY` from the application metadata and builds
`USER_AGENT` with the reusable User-Agent snippet. Projects that make HTTP
requests can use `USER_AGENT` as a header or pass `HOST_IDENTITY` to
`build_user_agent()` when composing an application-to-dependency identity chain.
The primary host identity comes first in the chain. This example app does not
make HTTP requests.

## CLI settings example

The `print-settings` command demonstrates how to use `get_context_settings(ctx)`
from `cli.helpers` to read the initialized `ApplicationSettings` object from the
host's Typer context using `SETTINGS_KEY`.
The standalone entry point supplies the object; an embedding application must
provide it without relying on the reusable command app to initialize settings.
The command writes the settings object's representation to standard output:

```shell
example --application-directory ./app-data print-settings
example --application-directory ./app-data print-settings | grep log_level
```

The representation can expose setting values. Projects created from this template
should exclude secrets from it (for example, with dataclass `repr=False` fields)
before using this command or sharing its output.
