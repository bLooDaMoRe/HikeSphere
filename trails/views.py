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
from .forms import TrailForm
from .models import Trail
from .serializers import TrailSerializer


class TrailListView(ListView):
    model = Trail
    template_name = "trails/trail_list.html"
    context_object_name = "trails"


class TrailDetailView(DetailView):
    model = Trail
    template_name = "trails/trail_detail.html"
    context_object_name = "trail"


class TrailCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Trail
    form_class = TrailForm
    template_name = "trails/trail_form.html"
    permission_required = "trails.add_trail"
    success_url = reverse_lazy("trails:list")


class TrailUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Trail
    form_class = TrailForm
    template_name = "trails/trail_form.html"
    context_object_name = "trail"
    permission_required = "trails.change_trail"
    success_url = reverse_lazy("trails:list")


class TrailDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Trail
    template_name = "trails/trail_confirm_delete.html"
    context_object_name = "trail"
    permission_required = "trails.delete_trail"
    success_url = reverse_lazy("trails:list")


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