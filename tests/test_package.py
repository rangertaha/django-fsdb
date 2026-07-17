"""Tests for package metadata and the forms module."""

from importlib import metadata

import pytest

import fsdb
from fsdb.forms import FileForm
from fsdb.models import System


def test_version_matches_installed_distribution():
    assert fsdb.__version__ == metadata.version("django-fsdb")


def test_get_version_short_form():
    assert fsdb.get_version(short=True) == fsdb.get_version()  # final release: no suffix


def test_get_version_appends_prerelease_suffix(monkeypatch):
    monkeypatch.setitem(fsdb.__version_info__, "releaselevel", "alpha")
    assert fsdb.get_version() == "0.0.1a1"
    assert fsdb.get_version(short=True) == "0.0.1"


@pytest.mark.django_db
class TestFileForm:
    def test_valid_with_system_and_path(self):
        system = System.objects.create(name="Linux")
        form = FileForm(data={"system": system.pk, "path": "etc/hosts", "description": "hosts"})
        assert form.is_valid(), form.errors
        file = form.save()
        assert file.path == "etc/hosts"
        assert file.system == system

    def test_exposes_expected_fields(self):
        assert list(FileForm.base_fields) == [
            "system",
            "applications",
            "categories",
            "path",
            "description",
        ]
