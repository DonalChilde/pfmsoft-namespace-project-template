# CLI application directory

Pass `--application-directory PATH` before the command to select the directory
for application data and logs. It is created if needed and overrides the
environment or `.env` setting. Without the option, the configured default is used.

```shell
example --application-directory ./app-data format-json --from input.json
```

Run `example --version` to display the installed version.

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
