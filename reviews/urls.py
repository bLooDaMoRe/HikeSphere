from django.urls import path
from .views import (
    ReviewListView,
    ReviewCreateView,
    ReviewUpdateView,
    ReviewDeleteView,
)

app_name = "reviews"

urlpatterns = [
    path(
        "trail/<int:trail_pk>/",
        ReviewListView.as_view(),
        name="list",
    ),
    path(
        "trail/<int:trail_pk>/add/",
        ReviewCreateView.as_view(),
        name="add",
    ),
    path(
        "trail/<int:trail_pk>/<int:pk>/edit/",
        ReviewUpdateView.as_view(),
        name="update",
    ),
    path(
        "trail/<int:trail_pk>/<int:pk>/delete/",
        ReviewDeleteView.as_view(),
        name="delete",
    ),
]