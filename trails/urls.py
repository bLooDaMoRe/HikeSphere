from django.urls import path
from .views import (
    TrailCreateView,
    TrailDeleteView,
    TrailDetailAPIView,
    TrailDetailView,
    TrailListAPIView,
    TrailListView,
    TrailUpdateView,
)

app_name = "trails"

urlpatterns = [
    path("", TrailListView.as_view(), name="list"),
    path("create/", TrailCreateView.as_view(), name="create"),
    path("api/", TrailListAPIView.as_view(), name="api-list"),
    path("api/<int:pk>/", TrailDetailAPIView.as_view(), name="api-detail"),
    path("<int:pk>/", TrailDetailView.as_view(), name="detail"),
    path("<int:pk>/update/", TrailUpdateView.as_view(), name="update"),
    path("<int:pk>/delete/", TrailDeleteView.as_view(), name="delete"),
]