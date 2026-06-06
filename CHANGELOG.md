# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- Targeted Django 5.2+ and Python 3.10+ (previously Django 1.9 / Python 2).
- Modernized the codebase to current Django APIs: `__str__` instead of
  `__unicode__`, `gettext_lazy`, `django.urls.re_path`/`path` instead of
  `django.conf.urls.url`, and a dedicated `FsdbConfig` app config.
- Migrated packaging from `setup.py`/`requirements.txt` to a PEP 621
  `pyproject.toml`.

### Added

- Explicit `on_delete=CASCADE` on the `File.system` foreign key (now required by
  Django).
- Initial database migration (`fsdb/migrations/0001_initial.py`).
- `py.typed` marker, Ruff lint/format configuration, and mypy configuration.
- Expanded README with badges, install/quickstart, usage, and development docs.

### Removed

- The unused `django-fontawesome` dependency (icons are referenced only as CSS
  classes in templates).
- Python 2 era `django.utils.six` usage and `# -*- coding: utf-8 -*-` headers.

### Fixed

- Renamed the duplicated `slugify_system_name` signal receiver for `Category` to
  `slugify_category_name`.

## [0.0.1]

### Added

- Initial release: `System`, `Application`, `Category`, and `File` models with a
  Django admin, server-rendered list/detail views, a Django REST Framework API,
  and CSV export.

[Unreleased]: https://github.com/rangertaha/django-fsdb/compare/v0.0.1...HEAD
[0.0.1]: https://github.com/rangertaha/django-fsdb/releases/tag/v0.0.1
