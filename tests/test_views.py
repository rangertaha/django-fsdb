"""Tests for the server-rendered fsdb views and the CSV export."""

import csv
import io

import pytest
from django.http import Http404
from django.test import RequestFactory
from django.urls import reverse

from fsdb.models import Application, Category, File, System
from fsdb.views import (
    ApplicationViewDetail,
    ApplicationViewList,
    CategoryViewDetail,
    CategoryViewList,
)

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

    def test_shows_the_system_icon(self, client):
        system = System.objects.create(name="Linux", icon="fa-linux")
        File.objects.create(system=system, path="etc/hosts", name="hosts")
        response = client.get(reverse("fsdb-file-list"))
        assert b'class="fa fa-linux"' in response.content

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

    def test_missing_path_returns_404(self, client, system):
        response = client.get(reverse("fsdb-file-detail", args=["no/such/file"]))
        assert response.status_code == 404


class TestSystemViews:
    def test_list_renders(self, client, system):
        response = client.get(reverse("fsdb-system-list"))
        assert response.status_code == 200
        assert "fsdb/system_list.html" in [t.name for t in response.templates]
        assert system in response.context["object_list"]

    def test_detail_renders(self, client, system):
        response = client.get(reverse("fsdb-system-detail", args=[system.slug]))
        assert response.status_code == 200
        assert "fsdb/system_detail.html" in [t.name for t in response.templates]
        assert response.context["object"] == system

    def test_detail_missing_slug_returns_404(self, client, system):
        response = client.get(reverse("fsdb-system-detail", args=["no-such-system"]))
        assert response.status_code == 404


class TestCategoryViews:
    def test_list_renders(self):
        Category.objects.create(name="Config")
        request = RequestFactory().get("/categories")
        response = CategoryViewList.as_view()(request)
        assert response.status_code == 200
        response.render()
        assert response.template_name == ["fsdb/category_list.html"]

    def test_detail_renders(self):
        category = Category.objects.create(name="Config")
        request = RequestFactory().get(f"/categories/{category.pk}")
        response = CategoryViewDetail.as_view()(request, pk=category.pk)
        assert response.status_code == 200
        response.render()
        assert response.context_data["object"] == category

    def test_detail_missing_object_raises_404(self):
        request = RequestFactory().get("/categories/999")
        with pytest.raises(Http404):
            CategoryViewDetail.as_view()(request, pk=999)


class TestApplicationViews:
    def test_list_renders(self):
        Application.objects.create(name="firefox")
        request = RequestFactory().get("/applications")
        response = ApplicationViewList.as_view()(request)
        assert response.status_code == 200
        response.render()
        assert response.template_name == ["fsdb/application_list.html"]

    def test_detail_renders(self):
        app = Application.objects.create(name="firefox", version="1.0")
        request = RequestFactory().get(f"/applications/{app.pk}")
        response = ApplicationViewDetail.as_view()(request, pk=app.pk)
        assert response.status_code == 200
        response.render()
        assert response.context_data["object"] == app

    def test_detail_missing_object_raises_404(self):
        request = RequestFactory().get("/applications/999")
        with pytest.raises(Http404):
            ApplicationViewDetail.as_view()(request, pk=999)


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

    def test_records_without_names_are_exported(self, client):
        file = File.objects.create(system=System.objects.create(), path="etc/hosts")
        file.applications.add(Application.objects.create(), Application.objects.create(name="vim"))
        file.categories.add(Category.objects.create())

        response = client.get(reverse("fsdb-csv-download"))
        assert response.status_code == 200
        rows = list(csv.reader(io.StringIO(response.content.decode())))
        assert rows == [["", "etc/hosts", "", "", "vim", "", ""]]
