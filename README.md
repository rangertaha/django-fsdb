# django-fsdb

[![CI](https://github.com/rangertaha/django-fsdb/actions/workflows/ci.yml/badge.svg)](https://github.com/rangertaha/django-fsdb/actions/workflows/ci.yml)
[![Coverage](https://img.shields.io/endpoint?url=https://rangertaha.github.io/django-fsdb/coverage.json)](https://github.com/rangertaha/django-fsdb/actions/workflows/pages.yml)
[![PyPI](https://img.shields.io/pypi/v/django-fsdb)](https://pypi.org/project/django-fsdb/)
[![Python](https://img.shields.io/pypi/pyversions/django-fsdb)](https://pypi.org/project/django-fsdb/)
[![Docs](https://img.shields.io/badge/docs-github%20pages-blue)](https://rangertaha.github.io/django-fsdb/)
[![License](https://img.shields.io/github/license/rangertaha/django-fsdb)](LICENSE)

A reusable Django app for cataloging filesystem files, the systems and
applications that own them, and ranking which are important.

* `System`, `Application`, `Category` and `File` models with a Django admin
* List and detail pages for files and systems, with search
* A [Django REST Framework](https://www.django-rest-framework.org/) API under `/api/`
* CSV export of every file
* Cached file counts on systems, applications and categories

Docs: https://rangertaha.github.io/django-fsdb/

## Requirements

* Python 3.12+
* [Django](https://www.djangoproject.com/) 5.2 LTS
* [Django REST Framework](https://www.django-rest-framework.org/) 3.18+

## Installation

```bash
pip install django-fsdb
```

## Configuration

Add the app and Django REST Framework to `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    # ...
    "rest_framework",
    "fsdb",
]
```

Include the URLs last in your `urls.py`, since they end with a catch-all for
file paths:

```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("fsdb.urls")),
]
```

Then create the tables:

```bash
python manage.py migrate
```

The templates extend your project's `base.html` and include
`snippets/navbar.html`, `snippets/pagination.html` and `snippets/disqus.html`.
See [Templates](https://rangertaha.github.io/django-fsdb/usage.html#templates)
for a minimal set.

The API uses your `REST_FRAMEWORK` settings. With the DRF defaults anyone can
write to it, so set a permission class for anything that isn't local:

```python
REST_FRAMEWORK = {
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAdminUser"],
}
```

## Usage

Add files through the admin or the API:

```bash
curl -X POST -d path=/etc/hosts -d name=hosts http://localhost:8000/api/files/
curl http://localhost:8000/api/files/
```

| URL              | Shows                                    |
| ---------------- | ---------------------------------------- |
| `/`              | Files, 10 per page, `?q=` to search      |
| `/<path>`        | One file, looked up by its path          |
| `/system`        | Systems                                  |
| `/system/<slug>` | One system and its files                 |
| `/filelist.csv`  | CSV export of every file                 |
| `/api/`          | Files, systems, applications, categories |

File counts are kept up to date by model signals. After bulk changes that
skip signals, like `QuerySet.update()`, recount them:

```bash
python manage.py collect_fsdb_stats
```

## Development

```bash
git clone https://github.com/rangertaha/django-fsdb.git
cd django-fsdb
uv sync --all-extras
uv run pytest
```

There's a demo project in [`example/`](example/):

```bash
cd example
uv run python manage.py migrate
uv run python manage.py runserver
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the full set of checks.

## License

[MIT](LICENSE)
