# Contributing

Bug reports and pull requests are welcome.

## Development

The project uses [uv](https://docs.astral.sh/uv/). This creates `.venv` with
the app, the dev tools and the docs dependencies:

```sh
git clone https://github.com/rangertaha/django-fsdb.git
cd django-fsdb
uv sync --all-extras
```

Run the same checks CI runs before opening a pull request:

```sh
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest
uv run pip-audit --skip-editable
uv run sphinx-build -W -b html docs docs/_build/html
```

## Pull requests

Keep a pull request to one change, add a test for any bug it fixes, and add a
line under `## [Unreleased]` in `CHANGELOG.md` for anything a user would notice.
