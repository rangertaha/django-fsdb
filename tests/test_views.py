"""Tests for the server-rendered fsdb views and the CSV export."""

import csv
import io

import pytest
from django.urls import reverse

from fsdb.models import Application, Category, File, System

pytestmark = pytest.mark.django_db


@pytest.fixture
def system():
    return System.objects.create(name="Linux")


class TestFileList:
    def test_renders_file_list_template(self, client, system):
        File.objects.create(system=system, path="etc/hosts", name="hosts")
        response = client.get(reverse("fsdb-file-list"))
        assert response.status_code == 200
        assert "fsdb/file_list.html" in [t.name for t in response.templates]
        assert list(response.context["object_list"]) == list(File.objects.all())

    def test_context_includes_sidebar_collections(self, client, system):
        app = Application.objects.create(name="firefox")
        category = Category.objects.create(name="Config")
        response = client.get(reverse("fsdb-file-list"))
        assert system in response.context["systems"]
        assert app in response.context["applications"]
        assert category in response.context["categories"]

    def test_paginates_by_ten(self, client, system):
        for i in range(15):
            File.objects.create(system=system, path=f"etc/file{i:02d}", rank=i)
        response = client.get(reverse("fsdb-file-list"))
        assert len(response.context["object_list"]) == 10
        response = client.get(reverse("fsdb-file-list"), {"page": 2})
        assert len(response.context["object_list"]) == 5

    def test_search_returns_only_matching_active_files(self, client, system):
        File.objects.create(system=system, path="etc/hosts", active=True)
        File.objects.create(system=system, path="etc/passwd", active=True)
        File.objects.create(system=system, path="etc/hostname", active=False)
        response = client.get(reverse("fsdb-file-list"), {"q": "host"})
        paths = [f.path for f in response.context["object_list"]]
        assert paths == ["etc/hosts"]

    def test_without_query_lists_all_files(self, client, system):
        File.objects.create(system=system, path="etc/hosts", active=True)
        File.objects.create(system=system, path="etc/passwd", active=False)
        response = client.get(reverse("fsdb-file-list"))
        assert len(response.context["object_list"]) == 2


class TestFileDetail:
    def test_looks_up_file_by_path(self, client, system):
        file = File.objects.create(system=system, path="var/log/syslog", name="syslog")
        url = reverse("fsdb-file-detail", args=[file.path])
        response = client.get(url)
        assert response.status_code == 200
        assert response.context["object"] == file
        assert "fsdb/file_detail.html" in [t.name for t in response.templates]


class TestCsvDownload:
    def test_streams_a_csv_attachment(self, client, system):
        file = File.objects.create(
            system=system, path="etc/hosts", name="hosts", rank=5, description="host map"
        )
        file.applications.add(Application.objects.create(name="firefox"))
        file.categories.add(Category.objects.create(name="Config"))

        response = client.get(reverse("fsdb-csv-download"))
        assert response.status_code == 200
        assert response["Content-Type"].startswith("text/csv")
        assert response["Content-Disposition"] == 'attachment; filename="filelist.csv"'

        rows = list(csv.reader(io.StringIO(response.content.decode())))
        assert rows == [["5", "etc/hosts", "hosts", "Linux", "firefox", "Config", "host map"]]

    def test_empty_database_yields_empty_csv(self, client):
        response = client.get(reverse("fsdb-csv-download"))
        assert response.status_code == 200
        assert response.content == b""
