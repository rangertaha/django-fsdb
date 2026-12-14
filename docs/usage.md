# Usage

## Setup

Add the app and Django REST Framework to `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    # ...
    "rest_framework",
    "fsdb",
]
```

Include the URLs in your project's `urls.py`. The fsdb patterns end with a
catch-all for file paths, so put them last:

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

## Templates

The fsdb templates extend `base.html` and include `snippets/navbar.html`,
`snippets/pagination.html` and `snippets/disqus.html` from your project. They
fill these blocks: `navbar`, `breadcrumb`, `lsidebar`, `rsidebar` and
`content`. A minimal `base.html`:

```html
<!DOCTYPE html>
<html lang="en">
<head><title>fsdb</title></head>
<body>
{% block navbar %}{% endblock %}
{% block breadcrumb %}{% endblock %}
{% block lsidebar %}{% endblock %}
{% block content %}{% endblock %}
{% block rsidebar %}{% endblock %}
</body>
</html>
```

The snippets can be empty files. The `example/` project in the repo has a full
Bootstrap layout.

## Pages

| URL               | Name                 | Shows                               |
| ----------------- | -------------------- | ----------------------------------- |
| `/`               | `fsdb-file-list`     | Files, 10 per page, `?q=` to search |
| `/<path>`         | `fsdb-file-detail`   | One file, looked up by its path     |
| `/system`         | `fsdb-system-list`   | Systems                             |
| `/system/<slug>`  | `fsdb-system-detail` | One system and its files            |
| `/filelist.csv`   | `fsdb-csv-download`  | CSV export of every file            |

Search matches `?q=` against the path of files marked `active`.

## REST API

A DRF `DefaultRouter` is mounted under `/api/`:

* `/api/files/`
* `/api/systems/`
* `/api/applications/`
* `/api/categories/`

```bash
curl -s http://localhost:8000/api/files/
```

The endpoints use your `REST_FRAMEWORK` settings. With the DRF defaults
anyone can write to them, so set a permission class for anything that isn't
local:

```python
REST_FRAMEWORK = {
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAdminUser"],
}
```

## CSV export

`/filelist.csv` has one row per file: rank, path, name, system, applications,
categories and description.

## File counts

`System`, `Application` and `Category` each keep a cached `count` of their
files. It's updated when a file is saved or deleted, or when its applications
or categories change. Bulk operations like `QuerySet.update()` and
`bulk_create()` skip model signals, so recount after them:

```bash
python manage.py collect_fsdb_stats
```
