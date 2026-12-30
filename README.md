# users-api
A simple users management api built with fastapi and Claude. This project is built to experiment with AI and Matt Pocock skills.

## Development

Requires Python 3.12 or newer (tested on 3.14) and [direnv](https://direnv.net/). `direnv allow` creates and activates the `.venv` virtual environment; local secrets go in an untracked `.env` file.

```bash
make init      # create .venv only
make install   # create .venv and (re)install the app with dev tools
make dev       # run the server with reload on http://127.0.0.1:8000 (installs first if needed)
make test      # run the test suite in memory (no databases needed)
make lint      # ruff lint and format check, mypy type check
make format    # apply ruff fixes and formatting
```

### Databases

Postgres 16 and Redis run in Docker Compose (`compose.yaml`), bound to `127.0.0.1`.

```bash
make db-up          # start Postgres and Redis and wait until they are healthy
make migrate        # apply Alembic migrations to the dev database
make test-postgres  # run the same test suite against real Postgres (its own users_api_test database)
make db-down        # stop them (data stays in the postgres-data volume)
```

The service uses in-memory storage unless `USERS_API_STORAGE=postgres`; see `.env.example`.

The domain language lives in `GLOSSARY.md` and the architecture decisions in `docs/adr/`.
