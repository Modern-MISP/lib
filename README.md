# Modern MISP - Lib

[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff) [![Conventional Commits](https://img.shields.io/badge/Conventional_Commits-1.0.0-orange.svg)](https://conventionalcommits.org)

This repository contains `mmisp-lib`, the library package shared by the [Modern MISP](https://gitlab.kit.edu/kit/kit-cert/mmisp) API and worker repositories. It provides the core building blocks used by both services, including database models and migrations, API schemas, the workflow engine, the plugin system, and the `mmisp-db` command line tool.

## Packages

- `mmisp.api_schemas` – Pydantic schemas for transferring API data (events, attributes, users, organisations, workflows, ...)
- `mmisp.db` – SQLAlchemy database models and Alembic migrations
- `mmisp.lib` – core business logic (attributes, tags, galaxies, permissions, distribution, settings, ...)
- `mmisp.plugins` – plugin system, including enrichment plugins
- `mmisp.util` – general utilities (crypto, async download, GitHub access, ...)
- `mmisp.workflows` – workflow engine (graph, execution, modules, MISP core format, legacy support)
- `mmisp.commandline_tool` – the `mmisp-db` command line tool (installed as a script entry point)

## Requirements

- Python `>= 3.11`
- [Docker](https://www.docker.com) `latest-stable` (for the local MySQL test database)

## Getting Started

Install [uv](https://docs.astral.sh/uv/) and install all dependencies by typing `uv sync` into your terminal. Start your local database container using `make up`.

Create a file called `.env` and copy the contents of `.env.example` into it.

The `mmisp-db` tool is installed into the project environment together with the package. Run it with:

```sh
uv run mmisp-db -- --help
```

Available commands include:

- Database migrations: `db-migrate`, `db-upgrade`, `db-revision`, `db-current`, `db-stamp`
- Initial setup: `setup`
- User management: `create-user`, `change-password`, `change-email`, `change-role`, `delete-user`
- Organisation management: `create-organisation`, `edit-organisation`, `delete-organisation`

To set up the database run `uv run mmisp-db setup` and then create your user account via `uv run mmisp-db create-user`. In case you have not created a new organisation yet, please add your account to the setup basic organisation: `ghost_org`.

Run tests using `ENV_FILE=.env.test uv run pytest tests` (local database container required) or `ENV_FILE=.env.test.lite uv run pytest tests` (SQLite-based, no container needed).

## Documentation

Detailed documentation is available in the [`docs`](./docs) directory and can be served with [mkdocs](https://www.mkdocs.org):

```sh
uv run mkdocs serve
```
