from django.urls import path

from .views import (
    FavoriteListView,
    FavoriteCreateView,
    FavoriteDeleteView,
)

app_name = "favorites"

urlpatterns = [
    path("", FavoriteListView.as_view(), name="list"),
    path("add/", FavoriteCreateView.as_view(), name="add"),
    path("<int:pk>/delete/", FavoriteDeleteView.as_view(), name="delete"),
]