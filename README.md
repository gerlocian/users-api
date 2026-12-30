# users-api
A simple users management api built with fastapi and Claude. This project is built to experiment with AI and Matt Pocock skills.

## Development

Requires Python 3.12 or newer (tested on 3.14) and [direnv](https://direnv.net/). `direnv allow` creates and activates the `.venv` virtual environment; local secrets go in an untracked `.env` file.

```bash
make init      # create .venv only
make install   # create .venv and (re)install the app with dev tools
make dev       # run the server with reload on http://127.0.0.1:8000 (installs first if needed)
make test      # run the test suite
make lint      # ruff lint and format check
make format    # apply ruff fixes and formatting
```

The domain language lives in `GLOSSARY.md` and the architecture decisions in `docs/adr/`.
