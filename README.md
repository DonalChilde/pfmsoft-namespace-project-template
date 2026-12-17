# CLI application directory

Pass `--application-directory PATH` before the command to select the directory
for application data and logs. It is created if needed and overrides the
environment or `.env` setting. Without the option, the configured default is used.

```shell
example --application-directory ./app-data format-json --from input.json
```

Run `example --version` to display the installed version.
