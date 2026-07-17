# django-fsdb

[![CI](https://github.com/rangertaha/django-fsdb/actions/workflows/ci.yml/badge.svg)](https://github.com/rangertaha/django-fsdb/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.12%2B-blue.svg)](https://www.python.org/)
[![Django](https://img.shields.io/badge/django-5.2%20LTS-092E20.svg)](https://www.djangoproject.com/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Code style: Ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)

A reusable Django app for cataloging filesystem files the systems and
applications that own them, the categories they belong to, and a rank for
deciding which files are important.

It ships Django models, an admin, server-rendered list/detail pages, a
[Django REST Framework](https://www.django-rest-framework.org/) API, and a CSV
export, so you can drop file metadata into any Django project and browse or query
it immediately.

## Contents

- [Install](#install)
- [Quickstart](#quickstart)
- [Usage](#usage)
- [Configuration](#configuration)
- [Development](#development)

## Install

```bash
pip install django-fsdb
```

Or install the current source directly from GitHub:

```bash
pip install "git+https://github.com/rangertaha/django-fsdb.git"
```

Requires Python 3.12+ and Django 5.2 (LTS).

## Quickstart

1. Add the app and Django REST Framework to `INSTALLED_APPS`:

   ```python
   INSTALLED_APPS = [
       # ...
       "rest_framework",
       "fsdb",
   ]
   ```

2. Include the URLs in your project's `urls.py`:

   ```python
   from django.urls import include, re_path

   urlpatterns = [
       # ...
       re_path(r"", include("fsdb.urls")),
   ]
   ```

3. Create the database tables:

   ```bash
   python manage.py migrate
   ```

4. Start the server and browse to the file list at `/`, or the REST API at
   `/api/`:

   ```bash
   python manage.py runserver
   ```

## Usage

The app exposes four models — `System`, `Application`, `Category`, and `File` —
which you can populate through the Django admin or the REST API.

### Web pages

| URL pattern        | View              | Name                 |
| ------------------ | ----------------- | -------------------- |
| `/`                | File list         | `fsdb-file-list`     |
| `/<path>`          | File detail       | `fsdb-file-detail`   |
| `/system`          | System list       | `fsdb-system-list`   |
| `/system/<slug>`   | System detail     | `fsdb-system-detail` |
| `/filelist.csv`    | CSV export        | `fsdb-csv-download`  |

The file list supports search via a `?q=` query parameter and is paginated.

### REST API

A `DefaultRouter` is mounted under `/api/` with endpoints for each model:

- `/api/files/`
- `/api/systems/`
- `/api/applications/`
- `/api/categories/`

### CSV export

`GET /filelist.csv` returns a CSV with one row per file: rank, path, name,
system, applications, categories, and description.

## Configuration

`django-fsdb` works with Django and DRF defaults. To paginate or restrict the
REST API, configure DRF as usual in your settings:

```python
REST_FRAMEWORK = {
    "DEFAULT_PERMISSION_CLASSES": ("rest_framework.permissions.IsAdminUser",),
    "PAGE_SIZE": 10,
}
```

## Development

A runnable demo project lives in [`example/`](example/).

```bash
git clone https://github.com/rangertaha/django-fsdb.git
cd django-fsdb
pip install -e ".[dev]"

# Run the example project
cd example
python manage.py migrate
python manage.py runserver
```

Run the test suite (pytest + pytest-django, with coverage) and the linters
from the repository root:

```bash
pytest
ruff check .
ruff format .
mypy fsdb
```

The tests use an in-memory SQLite database and self-contained settings in
[`tests/settings.py`](tests/settings.py); they never touch real data.

## License

Released under the [MIT License](LICENSE).
