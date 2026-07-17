"""Tests for the collect_fsdb_stats management command."""

import io

import pytest
from django.core.management import call_command

from fsdb.models import Application, Category, File, System

pytestmark = pytest.mark.django_db


def test_recomputes_stale_counts():
    system = System.objects.create(name="Linux")
    app = Application.objects.create(name="firefox")
    category = Category.objects.create(name="Config")
    for path in ("etc/hosts", "etc/passwd"):
        file = File.objects.create(system=system, path=path)
        file.applications.add(app)
        file.categories.add(category)

    # Force the cached counts out of date.
    System.objects.update(count=99)
    Application.objects.update(count=99)
    Category.objects.update(count=99)

    call_command("collect_fsdb_stats")

    system.refresh_from_db()
    app.refresh_from_db()
    category.refresh_from_db()
    assert system.count == 2
    assert app.count == 2
    assert category.count == 2


def test_reports_number_of_updated_records():
    System.objects.create(name="Linux")
    out = io.StringIO()
    call_command("collect_fsdb_stats", stdout=out)
    assert "1" in out.getvalue()
