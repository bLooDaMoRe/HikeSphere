from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)
from .forms import LocationForm
from .models import Location


class LocationListView(ListView):
    model = Location
    template_name = "locations/location_list.html"
    context_object_name = "locations"


class LocationDetailView(DetailView):
    model = Location
    template_name = "locations/location_detail.html"
    context_object_name = "location"


class LocationCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Location
    form_class = LocationForm
    template_name = "locations/location_form.html"
    permission_required = "locations.add_location"
    success_url = reverse_lazy("locations:list")


class LocationUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Location
    form_class = LocationForm
    template_name = "locations/location_form.html"
    context_object_name = "location"
    permission_required = "locations.change_location"
    success_url = reverse_lazy("locations:list")


class LocationDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Location
    template_name = "locations/location_confirm_delete.html"
    context_object_name = "location"
    permission_required = "locations.delete_location"
    success_url = reverse_lazy("locations:list")