from django.urls import include, re_path
from rest_framework import routers

from .views import (
    ApplicationAPIViewSet,
    CategoryAPIViewSet,
    FileAPIViewSet,
    FileViewDetail,
    FileViewList,
    SystemAPIViewSet,
    SystemViewDetail,
    SystemViewList,
    csv_download,
)

router = routers.DefaultRouter()
router.register(r"files", FileAPIViewSet)
router.register(r"systems", SystemAPIViewSet)
router.register(r"applications", ApplicationAPIViewSet)
router.register(r"categories", CategoryAPIViewSet)


urlpatterns = [
    re_path(r"^api/", include(router.urls)),
    # Systems
    re_path(r"^system$", SystemViewList.as_view(), name="fsdb-system-list"),
    re_path(r"^system/(?P<slug>.*)$", SystemViewDetail.as_view(), name="fsdb-system-detail"),
    # Files
    re_path(r"^filelist.csv$", csv_download, name="fsdb-csv-download"),
    re_path(r"^$", FileViewList.as_view(), name="fsdb-file-list"),
    re_path(r"^(?P<path>.*)$", FileViewDetail.as_view(), name="fsdb-file-detail"),
]
