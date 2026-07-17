# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- Raised the minimum supported Python to 3.12 (per SPEC 0) and added Python
  3.14 to the supported/tested versions; the CI matrix now covers 3.12–3.14.
- Pinned Django to the 5.2 LTS line (`Django>=5.2,<6.0`, supported until
  April 2028) and raised the Django REST Framework floor to 3.16
  (currently resolving to 3.17.x).
- Bumped Ruff/mypy targets to Python 3.12 and pinned `django-stubs` to the
  5.2 line to match the Django LTS.
- Enabled the `django-stubs` mypy plugin so model fields type-check without
  per-field annotations.

- Targeted Django 5.2+ and Python 3.10+ (previously Django 1.9 / Python 2).
- Modernized the codebase to current Django APIs: `__str__` instead of
  `__unicode__`, `gettext_lazy`, `django.urls.re_path`/`path` instead of
  `django.conf.urls.url`, and a dedicated `FsdbConfig` app config.
- Migrated packaging from `setup.py`/`requirements.txt` to a PEP 621
  `pyproject.toml`.

### Added

- A full test suite (`tests/`, 53 tests) covering models, signals, views, the
  REST API, the admin, forms, and the management command, run with
  pytest/pytest-django and coverage (pytest configuration in `pyproject.toml`,
  wired into CI).
- Implemented the `collect_fsdb_stats` management command (previously an empty
  stub): it now recomputes the cached file counts for systems, applications,
  and categories.
- Explicit `on_delete=CASCADE` on the `File.system` foreign key (now required by
  Django).
- Initial database migration (`fsdb/migrations/0001_initial.py`).
- `py.typed` marker, Ruff lint/format configuration, and mypy configuration.
- Expanded README with badges, install/quickstart, usage, and development docs.

### Removed

- The unused `django-fontawesome` dependency (icons are referenced only as CSS
  classes in templates).
- Python 2 era `django.utils.six` usage and `# -*- coding: utf-8 -*-` headers.
- The empty placeholder `fsdb/tests.py` (replaced by the `tests/` package).

### Fixed

- Renamed the duplicated `slugify_system_name` signal receiver for `Category` to
  `slugify_category_name`.

## [0.0.1] - 2016-04-27

### Added

- Initial release: `System`, `Application`, `Category`, and `File` models with a
  Django admin, server-rendered list/detail views, a Django REST Framework API,
  and CSV export.

[Unreleased]: https://github.com/rangertaha/django-fsdb/compare/v0.0.1...HEAD
[0.0.1]: https://github.com/rangertaha/django-fsdb/releases/tag/v0.0.1
