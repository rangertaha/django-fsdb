"""Tests for package metadata and the forms module."""

from importlib import metadata

import pytest

import fsdb
from fsdb.forms import FileForm
from fsdb.models import System


def test_version_matches_installed_distribution():
    assert fsdb.__version__ == metadata.version("django-fsdb")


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
