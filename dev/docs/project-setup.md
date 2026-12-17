# New project setup checklist

Use this checklist after creating a repository from the template. Adapt or remove
the examples and optional features to suit the new project.

## Project identity and package

- [ ] Choose the distribution name, import package name, repository URL, and
      CLI command name. The distribution name and import package name can differ.
- [ ] In [`pyproject.toml`](../../pyproject.toml), update the project name,
      version, description, authors, URLs, and `[project.scripts]` entry point.
      Update `[tool.uv.build-backend]` `module-name` to the new import package.
- [ ] Rename `src/pfmsoft/example_project` and its matching test directory
      `tests/pfmsoft/example_project`. Retain the `pfmsoft` namespace unless the
      new project intentionally uses a different namespace.
- [ ] Update imports, module paths, and example names throughout the source,
      tests, and documentation. In particular, update the package name passed to
      `importlib.resources.files()` in
      [`settings.py`](../../src/pfmsoft/example_project/settings.py), so the
      packaged default config remains accessible.
- [ ] Update the metadata in
      [`__init__.py`](../../src/pfmsoft/example_project/__init__.py). Ensure
      `__app_name__` matches the distribution name in `pyproject.toml`; it is
      used for version lookup, the application directory, the environment
      prefix, and the User-Agent identity.
- [ ] Review the Python version in `pyproject.toml` and
      [`.python-version`](../../.python-version), and the project dependencies.
      Keep the supported version and development interpreter choices consistent.

## Application examples and configuration

- [ ] Replace or adapt the example application and CLI commands. Update the CLI
      help, entry point, and tests for the commands retained by the new project.
- [ ] Adapt the settings schema and packaged
      [`default_config.toml`](../../src/pfmsoft/example_project/default_config.toml)
      together. Review logging and the separation between settings inspection
      and initialization.
- [ ] Update any application-directory environment variable examples and local
      dotenv configuration for the new app name. Do not commit credentials or
      other secrets.
- [ ] Review `HOST_IDENTITY` and `USER_AGENT` in `settings.py` for the new
      package metadata. The template does not make HTTP requests.
- [ ] Review the reusable snippets and their uses. Their authoritative homes
      are external; do not modify snippet code without discussing the change
      with its maintainer.
- [ ] Review `print-settings` before adding sensitive values: its output is the
      settings object's representation and may expose those values.

## Documentation and development tools

- [ ] Replace the template overview, examples, and commands in
      [`README.md`](../../README.md) with the new project's information.
- [ ] Populate [`PROJECT-OVERVIEW.md`](../../PROJECT-OVERVIEW.md) with the
      project description, repository URL, architecture, key dependencies, and
      commands.
- [ ] Initialize [`CHANGELOG.md`](../../CHANGELOG.md) for the new project:
      update the active and commented release-link templates, starting version,
      dates, and overview placeholders to match the chosen release history and
      branch names.
- [ ] Review [`AGENTS.md`](../../AGENTS.md), commit guidance, and any inherited
      agent or skill instructions for the new project's conventions.
- [ ] Update package and test paths in
      [`.vscode/settings.json`](../../.vscode/settings.json).
- [ ] Review [`justfile`](../../justfile) recipes before using them. Its `docs`
      recipe currently references Sphinx and `src/eve_argus`, rather than the
      template's Zensical setup and package.
- [ ] Review [`LICENSE`](../../LICENSE), package license metadata, and copyright
      notices for the new project.

## Repository and optional publishing

- [ ] Choose the branch and release workflow. If retaining `dev` and `main`,
      configure PR-only branch protection and required `CI / checks` after it
      has run; see [workflow.md](workflow.md). Adjust the CI branch filters and
      release guidance if using different branches.
- [ ] If publishing documentation, customize the existing
      [`zensical.toml`](../../zensical.toml) and pages under `docs/`, then follow
      [zensical-setup.md](zensical-setup.md) for deployment.
- [ ] If publishing to PyPI, enable and adapt the commented jobs and replace
      placeholders in
      [`pypi-publish.yaml`](../../.github/workflows/pypi-publish.yaml). The
      template workflow currently runs only a placeholder job. Configure the
      trusted publishers and GitHub environments described in
      [pypi-setup.md](pypi-setup.md).

## Verify the new project

- [ ] Search tracked files for old package names, repository URLs, example
      commands, and placeholders; review any intentional references.
- [ ] Run `uv sync` to update the environment and lockfile after metadata or
      dependency changes.
- [ ] Run `uv run pytest`, `uv run ruff check`, `uv run ruff format --check`,
      and `uv build`.
- [ ] Smoke-test the renamed CLI, default config creation, and package resource
      access. Confirm the repository's CI checks pass.
