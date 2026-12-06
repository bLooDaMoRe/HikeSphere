from django.urls import path

from .views import (
    ActivityCreateView,
    ActivityDeleteView,
    ActivityDetailView,
    ActivityListView,
    ActivityUpdateView,
    ApproveParticipationView,
    CancelParticipationView,
    JoinActivityView,
    activity_upcoming_async_view,
)

app_name = "activities"

urlpatterns = [
    path("", ActivityListView.as_view(), name="list"),
    path("async/", activity_upcoming_async_view, name="async_list"),
    path("<int:pk>/", ActivityDetailView.as_view(), name="detail"),
    path("create/", ActivityCreateView.as_view(), name="create"),
    path("<int:pk>/update/", ActivityUpdateView.as_view(), name="update"),
    path("<int:pk>/delete/", ActivityDeleteView.as_view(), name="delete"),
    path("<int:pk>/join/", JoinActivityView.as_view(), name="join"),
    path(
        "<int:pk>/participations/<int:participation_pk>/approve/",
        ApproveParticipationView.as_view(),
        name="approve_participation",
    ),
    path("<int:pk>/cancel/", CancelParticipationView.as_view(), name="cancel"),
]