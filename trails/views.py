from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)
from rest_framework import generics
from rest_framework.permissions import AllowAny

from favorites.models import Favorite
from locations.models import Location
from .forms import TrailForm
from .models import Trail
from .serializers import TrailSerializer


class TrailListView(ListView):
    model = Trail
    template_name = "trails/trail_list.html"
    context_object_name = "trails"
    allowed_sort_fields = {"name", "-name", "distance", "-distance"}

    def get_queryset(self):
        queryset = Trail.objects.all()

        difficulty = self.request.GET.get("difficulty")
        if difficulty:
            queryset = queryset.filter(difficulty=difficulty)

        location = self.request.GET.get("location")
        if location:
            queryset = queryset.filter(location_id=location)

        sort = self.request.GET.get("sort")
        if sort not in self.allowed_sort_fields:
            sort = "name"

        return queryset.order_by(sort)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["locations"] = Location.objects.all()
        return context


class TrailDetailView(DetailView):
    model = Trail
    template_name = "trails/trail_detail.html"
    context_object_name = "trail"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated:
            favorite_id = (
                Favorite.objects.filter(
                    user=self.request.user,
                    trail=self.object,
                )
                .values_list("pk", flat=True)
                .first()
            )
            context["is_favorite"] = favorite_id is not None
            context["favorite_id"] = favorite_id
        else:
            context["is_favorite"] = False
            context["favorite_id"] = None
        return context


class TrailCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Trail
    form_class = TrailForm
    template_name = "trails/trail_form.html"
    permission_required = "trails.add_trail"
    success_url = reverse_lazy("trails:list")

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        return super().form_valid(form)


class TrailUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Trail
    form_class = TrailForm
    template_name = "trails/trail_form.html"
    context_object_name = "trail"
    permission_required = "trails.change_trail"
    success_url = reverse_lazy("trails:list")

    def get_queryset(self):
        queryset = Trail.objects.all()
        if self.request.user.is_superuser:
            return queryset
        if self.request.user.groups.filter(name="Trail Managers").exists():
            return queryset
        return queryset.filter(created_by=self.request.user)


class TrailDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Trail
    template_name = "trails/trail_confirm_delete.html"
    context_object_name = "trail"
    permission_required = "trails.delete_trail"
    success_url = reverse_lazy("trails:list")

    def get_queryset(self):
        queryset = Trail.objects.all()
        if self.request.user.is_superuser:
            return queryset
        if self.request.user.groups.filter(name="Trail Managers").exists():
            return queryset
        return queryset.filter(created_by=self.request.user)


class TrailListAPIView(generics.ListAPIView):
    queryset = Trail.objects.all()
    serializer_class = TrailSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = Trail.objects.all()

        difficulty = self.request.query_params.get("difficulty")
        if difficulty:
            queryset = queryset.filter(difficulty=difficulty)

        location = self.request.query_params.get("location")
        if location:
            queryset = queryset.filter(location_id=location)

        return queryset


class TrailDetailAPIView(generics.RetrieveAPIView):
    queryset = Trail.objects.all()
    serializer_class = TrailSerializer
    permission_classes = [AllowAny]