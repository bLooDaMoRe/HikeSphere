from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views.generic import CreateView, DeleteView, ListView, UpdateView
from trails.models import Trail
from .forms import ReviewForm
from .models import Review


class ReviewListView(ListView):
    model = Review
    template_name = "reviews/review_list.html"
    context_object_name = "reviews"

    def get_queryset(self):
        self.trail = get_object_or_404(Trail, pk=self.kwargs["trail_pk"])
        return (
            Review.objects.filter(trail=self.trail)
            .select_related("user", "trail")
            .order_by("-created_at")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["trail"] = self.trail
        return context


class ReviewCreateView(LoginRequiredMixin, CreateView):
    model = Review
    form_class = ReviewForm
    template_name = "reviews/review_form.html"

    def dispatch(self, request, *args, **kwargs):
        self.trail = get_object_or_404(Trail, pk=self.kwargs["trail_pk"])
        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        return reverse("reviews:list", kwargs={"trail_pk": self.trail.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["trail"] = self.trail
        return context

    def form_valid(self, form):
        already_reviewed = Review.objects.filter(
            user=self.request.user,
            trail=self.trail,
        ).exists()

        if already_reviewed:
            messages.info(self.request, "You have already reviewed this trail.")
            return redirect(self.get_success_url())

        form.instance.user = self.request.user
        form.instance.trail = self.trail
        response = super().form_valid(form)
        messages.success(self.request, "Your review has been added.")
        return response


class ReviewUpdateView(LoginRequiredMixin, UpdateView):
    model = Review
    form_class = ReviewForm
    template_name = "reviews/review_form.html"
    context_object_name = "review"

    def get_queryset(self):
        self.trail = get_object_or_404(Trail, pk=self.kwargs["trail_pk"])
        return Review.objects.filter(
            user=self.request.user,
            trail=self.trail,
        ).select_related("user", "trail")

    def get_success_url(self):
        return reverse("reviews:list", kwargs={"trail_pk": self.trail.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["trail"] = self.trail
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Your review has been updated.")
        return response


class ReviewDeleteView(LoginRequiredMixin, DeleteView):
    model = Review
    template_name = "reviews/review_confirm_delete.html"
    context_object_name = "review"

    def get_queryset(self):
        self.trail = get_object_or_404(Trail, pk=self.kwargs["trail_pk"])
        return Review.objects.filter(
            user=self.request.user,
            trail=self.trail,
        ).select_related("user", "trail")

    def get_success_url(self):
        return reverse("reviews:list", kwargs={"trail_pk": self.trail.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["trail"] = self.trail
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Your review has been deleted.")
        return response