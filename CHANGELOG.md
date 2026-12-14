# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.2.0] - 2026-12-13

### Removed

- `fsdb.get_version()` and `fsdb.__version_info__`. Use `fsdb.__version__` or
  `importlib.metadata.version("django-fsdb")`.

### Fixed

- `fsdb.__version__` reported `0.0.1` in the 0.1.0 release.
- `System`, `Application` and `Category` counts were stale: moving a file to
  another system, deleting a file, or adding and removing applications or
  categories (from either side) didn't update them.
- Records without a name crashed `str()`, the admin and the CSV export, and a
  second `System` or `Category` without a name failed on the unique slug.
- `Application` showed `firefox:None` when it had no version; it now shows
  `firefox`.
- The file list never showed the system icon.
- `/api/files/` didn't include the file's `path` and `name`, and couldn't set
  them on create.
- The example project's pages returned 500 on current Django.

### Changed

- Raised the floors to Django 5.2.20 and Django REST Framework 3.18.
- Moved packaging from setuptools to hatchling, with dev tools in a uv
  dependency group and a committed `uv.lock`.
- `update_count()` uses a `COUNT` query and updates only the `count` column,
  and saving a `System`, `Application` or `Category` no longer writes `count`,
  so an object loaded earlier can't overwrite it.

### Added

- Sphinx docs on GitHub Pages, and a Read the Docs config.
- CI for lint, format, mypy, tests over Python 3.12 to 3.14, pip-audit and the
  docs build, plus CodeQL and Dependabot.

## [0.1.0] - 2026-12-13

### Changed

- Raised the minimum supported Python to 3.12 (per SPEC 0) and added Python
  3.14 to the supported/tested versions; the CI matrix now covers 3.12 to 3.14.
- Pinned Django to the 5.2 LTS line (`Django>=5.2,<6.0`, supported until
  April 2028) and raised the Django REST Framework floor to 3.16
  (currently resolving to 3.17.x).
- Bumped Ruff/mypy targets to Python 3.12 and pinned `django-stubs` to the
  5.2 line to match the Django LTS.
- Enabled the `django-stubs` mypy plugin so model fields type-check without
  per-field annotations.

- Targeted Django 5.2 (previously Django 1.9 / Python 2).
- Modernized the codebase to current Django APIs: `__str__` instead of
  `__unicode__`, `gettext_lazy`, `django.urls.re_path`/`path` instead of
  `django.conf.urls.url`, and a dedicated `FsdbConfig` app config.
- Migrated packaging from `setup.py`/`requirements.txt` to a PEP 621
  `pyproject.toml`.

### Added

- A full test suite (`tests/`, 67 tests) covering models, signals, views, the
  REST API, the admin, forms, and the management command, run with
  pytest/pytest-django and coverage (pytest configuration in `pyproject.toml`,
  wired into CI).
- Implemented the `collect_fsdb_stats` management command (previously an empty
  stub): it now recomputes the cached file counts for systems, applications,
  and categories.
- Explicit `on_delete=CASCADE` on the `File.system` foreign key (now required by
  Django).
- Initial database migration (`fsdb/migrations/0001_initial.py`).
- Templates for the system, category, and application list/detail views
  (`fsdb/system_list.html`, `fsdb/system_detail.html`, `fsdb/category_list.html`,
  `fsdb/category_detail.html`, `fsdb/application_list.html`,
  `fsdb/application_detail.html`); these views previously crashed with
  `TemplateDoesNotExist`.
- `py.typed` marker, Ruff lint/format configuration, and mypy configuration.
- Expanded README with badges, install/quickstart, usage, and development docs.

### Removed

- The unused `django-fontawesome` dependency (icons are referenced only as CSS
  classes in templates).
- Python 2 era `django.utils.six` usage and `# -*- coding: utf-8 -*-` headers.
- The empty placeholder `fsdb/tests.py` (replaced by the `tests/` package).

### Fixed

- Swapped `File.created`/`File.updated` timestamp semantics: `created` now uses
  `auto_now_add` (set once on insert) and `updated` uses `auto_now` (refreshed
  on every save) instead of the reverse
  (`fsdb/migrations/0002_alter_file_created_alter_file_system_and_more.py`).
- The cached `System.count` is now recomputed in a `post_save` signal, so it
  includes the file being saved (previously the `pre_save` recount ran before
  the insert and was off by one).
- `File.system` is now `null=True` (matching its `blank=True`), so files can be
  saved without a system and `POST /api/files/` can create records; the count
  signal skips files that have no system.
- The file detail view returns HTTP 404 for unknown paths instead of crashing
  with an unhandled `File.DoesNotExist` (HTTP 500).
- `FileAdmin.search_fields` referenced the `system` foreign key without a
  lookup, which made admin search crash; it now searches `system__name`.
- Renamed the duplicated `slugify_system_name` signal receiver for `Category` to
  `slugify_category_name`.

## 0.0.1 - 2016-04-27

### Added

- Initial release: `System`, `Application`, `Category`, and `File` models with a
  Django admin, server-rendered list/detail views, a Django REST Framework API,
  and CSV export.

[Unreleased]: https://github.com/rangertaha/django-fsdb/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/rangertaha/django-fsdb/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/rangertaha/django-fsdb/releases/tag/v0.1.0
