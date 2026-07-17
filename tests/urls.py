"""URL configuration for the test suite: admin plus the fsdb app at the root."""

from django.contrib import admin
from django.urls import include, re_path

urlpatterns = [
    # The admin must come first: fsdb.urls ends with a catch-all pattern.
    re_path(r"^admin/", admin.site.urls),
    re_path(r"", include("fsdb.urls")),
]
