"""Tests for the Django REST Framework API mounted under /api/."""

import pytest

from fsdb.models import Application, Category, File, System

pytestmark = pytest.mark.django_db


@pytest.fixture
def catalog():
    system = System.objects.create(name="Linux")
    app = Application.objects.create(name="firefox", version="1.0")
    category = Category.objects.create(name="Config", rank=1)
    file = File.objects.create(system=system, path="etc/hosts", name="hosts", rank=5)
    file.applications.add(app)
    file.categories.add(category)
    return {"system": system, "application": app, "category": category, "file": file}


class TestApiRoot:
    def test_router_lists_all_endpoints(self, client):
        response = client.get("/api/", HTTP_ACCEPT="application/json")
        assert response.status_code == 200
        data = response.json()
        assert set(data) == {"files", "systems", "applications", "categories"}


class TestFileEndpoint:
    def test_list_serializes_relations_as_strings(self, client, catalog):
        response = client.get("/api/files/", HTTP_ACCEPT="application/json")
        assert response.status_code == 200
        (record,) = response.json()
        assert record["rank"] == 5
        assert record["path"] == "etc/hosts"
        assert record["name"] == "hosts"
        assert record["system"] == "Linux"
        assert record["applications"] == ["firefox:1.0"]
        assert record["categories"] == ["Config"]

    def test_create_without_system(self, client):
        response = client.post("/api/files/", {"rank": 3, "description": "no owner"})
        assert response.status_code == 201
        file = File.objects.get()
        assert file.system is None
        assert file.rank == 3

    def test_create_with_path_and_name(self, client):
        response = client.post("/api/files/", {"path": "etc/passwd", "name": "passwd"})
        assert response.status_code == 201
        assert response.json()["path"] == "etc/passwd"
        file = File.objects.get()
        assert (file.path, file.name) == ("etc/passwd", "passwd")

    def test_list_is_ordered_by_rank_descending(self, client, catalog):
        low = File.objects.create(system=catalog["system"], path="etc/passwd", rank=1)
        high = File.objects.create(system=catalog["system"], path="etc/shadow", rank=9)
        response = client.get("/api/files/", HTTP_ACCEPT="application/json")
        ranks = [record["rank"] for record in response.json()]
        assert ranks == [high.rank, 5, low.rank]


class TestSystemEndpoint:
    def test_list(self, client, catalog):
        response = client.get("/api/systems/", HTTP_ACCEPT="application/json")
        assert response.status_code == 200
        (record,) = response.json()
        assert record["name"] == "Linux"
        assert record["slug"] == "linux"

    def test_create(self, client):
        response = client.post("/api/systems/", {"name": "OpenBSD"})
        assert response.status_code == 201
        assert System.objects.filter(name="OpenBSD").exists()


class TestApplicationEndpoint:
    def test_list(self, client, catalog):
        response = client.get("/api/applications/", HTTP_ACCEPT="application/json")
        assert response.status_code == 200
        (record,) = response.json()
        assert record["name"] == "firefox"

    def test_create(self, client):
        response = client.post("/api/applications/", {"name": "chrome"})
        assert response.status_code == 201
        assert Application.objects.filter(name="chrome").exists()


class TestCategoryEndpoint:
    def test_list(self, client, catalog):
        response = client.get("/api/categories/", HTTP_ACCEPT="application/json")
        assert response.status_code == 200
        (record,) = response.json()
        assert record["name"] == "Config"

    def test_create(self, client):
        response = client.post("/api/categories/", {"name": "Caches"})
        assert response.status_code == 201
        assert Category.objects.get(name="Caches").slug == "caches"
