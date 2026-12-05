from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)
from .forms import TrailForm
from .models import Trail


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