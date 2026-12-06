from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponseNotAllowed
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView
from .models import Favorite


class FavoriteListView(LoginRequiredMixin, ListView):
    model = Favorite
    template_name = "favorites/favorite_list.html"
    context_object_name = "favorites"

    def get_queryset(self):
        return Favorite.objects.filter(user=self.request.user).select_related("trail")


class FavoriteCreateView(LoginRequiredMixin, CreateView):
    model = Favorite
    fields = ["trail"]
    template_name = "favorites/favorite_form.html"
    success_url = reverse_lazy("favorites:list")

    def form_valid(self, form):
        trail = form.cleaned_data["trail"]
        already_exists = Favorite.objects.filter(
            user=self.request.user,
            trail=trail,
        ).exists()

        if already_exists:
            messages.info(self.request, "Този маршрут вече е в любимите ти.")
            return redirect(self.success_url)

        form.instance.user = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, "Маршрутът беше добавен към любимите ти.")
        return response


class FavoriteDeleteView(LoginRequiredMixin, DeleteView):
    model = Favorite
    template_name = "favorites/favorite_confirm_delete.html"
    success_url = reverse_lazy("favorites:list")

    def get_queryset(self):
        return Favorite.objects.filter(user=self.request.user)

    def get(self, request, *args, **kwargs):
        return HttpResponseNotAllowed(["POST"])