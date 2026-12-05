from django.urls import path
from .views import (
    LocationCreateView,
    LocationDeleteView,
    LocationDetailView,
    LocationListView,
    LocationUpdateView,
)

app_name = "locations"

urlpatterns = [
    path("", LocationListView.as_view(), name="list"),
    path("create/", LocationCreateView.as_view(), name="create"),
    path("<int:pk>/", LocationDetailView.as_view(), name="detail"),
    path("<int:pk>/update/", LocationUpdateView.as_view(), name="update"),
    path("<int:pk>/delete/", LocationDeleteView.as_view(), name="delete"),
]