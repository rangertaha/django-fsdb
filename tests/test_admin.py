"""Tests for the fsdb Django admin registrations."""

import pytest
from django.contrib import admin
from django.contrib.auth.models import User
from django.urls import reverse

from fsdb.models import Application, Category, File, System

pytestmark = pytest.mark.django_db


@pytest.fixture
def admin_client(client):
    user = User.objects.create_superuser("admin", "admin@example.com", "password")
    client.force_login(user)
    return client


@pytest.mark.parametrize("model", [System, Application, Category, File])
def test_model_is_registered(model):
    assert model in admin.site._registry


def test_list_display_configuration():
    assert admin.site._registry[System].list_display == ("name", "description")
    assert admin.site._registry[File].list_display == ("rank", "type", "path", "description")


@pytest.mark.parametrize(
    "url_name",
    [
        "admin:fsdb_system_changelist",
        "admin:fsdb_application_changelist",
        "admin:fsdb_category_changelist",
        "admin:fsdb_file_changelist",
    ],
)
def test_changelists_render(admin_client, url_name):
    system = System.objects.create(name="Linux")
    File.objects.create(system=system, path="etc/hosts")
    response = admin_client.get(reverse(url_name))
    assert response.status_code == 200


def test_file_search_matches_on_system_name(admin_client):
    linux = System.objects.create(name="Linux")
    windows = System.objects.create(name="Windows")
    File.objects.create(system=linux, path="etc/hosts")
    File.objects.create(system=windows, path="C:/Windows/System32/drivers/etc/hosts")

    response = admin_client.get(reverse("admin:fsdb_file_changelist"), {"q": "Linux"})
    assert response.status_code == 200
    assert list(response.context["cl"].queryset.values_list("path", flat=True)) == ["etc/hosts"]
