# django-fsdb

A reusable Django app for cataloging filesystem files, the systems and
applications that own them, and ranking which are important.

It has four models (`System`, `Application`, `Category` and `File`), a Django
admin, list and detail pages, a [Django REST Framework](https://www.django-rest-framework.org/)
API and a CSV export.

```bash
pip install django-fsdb
```

```{toctree}
:maxdepth: 2

usage
api
changelog
```
