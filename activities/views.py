from asgiref.sync import sync_to_async
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView, View

from notifications.tasks import create_notification

from .forms import ActivityForm
from .models import Activity, Participation


class ActivityListView(ListView):
    model = Activity
    template_name = "activities/activity_list.html"
    context_object_name = "activities"

    def get_queryset(self):
        return (
            Activity.objects.filter(start_date__gte=timezone.now())
            .select_related("trail")
            .order_by("start_date")
        )


def _get_upcoming_activities():
    return list(
        Activity.objects.filter(start_date__gte=timezone.now())
        .select_related("trail")
        .order_by("start_date")
    )


async def activity_upcoming_async_view(request):
    response = await sync_to_async(
        render,
        thread_sensitive=True,
    )(
        request,
        "activities/activity_list.html",
        {
            "activities": await sync_to_async(
                _get_upcoming_activities,
                thread_sensitive=True,
            )()
        },
    )
    return response


class ActivityDetailView(DetailView):
    model = Activity
    template_name = "activities/activity_detail.html"
    context_object_name = "activity"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        activity = self.object

        confirmed_count = activity.participations.filter(
            status=Participation.Status.CONFIRMED
        ).count()
        spots_left = max(activity.max_participants - confirmed_count, 0)

        user_participation = None
        if self.request.user.is_authenticated:
            user_participation = activity.participations.filter(
                user=self.request.user
            ).first()

        context["confirmed_count"] = confirmed_count
        context["spots_left"] = spots_left
        context["user_participation"] = user_participation
        return context


class ActivityCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Activity
    form_class = ActivityForm
    template_name = "activities/activity_form.html"
    permission_required = "activities.add_activity"

    def form_valid(self, form):
        form.instance.organizer = self.request.user
        messages.success(self.request, "Activity created successfully.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("activities:detail", kwargs={"pk": self.object.pk})


class ActivityUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Activity
    form_class = ActivityForm
    template_name = "activities/activity_form.html"
    permission_required = "activities.change_activity"

    def get_queryset(self):
        return Activity.objects.filter(organizer=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, "Activity updated successfully.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("activities:detail", kwargs={"pk": self.object.pk})


class ActivityDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Activity
    template_name = "activities/activity_confirm_delete.html"
    permission_required = "activities.delete_activity"
    success_url = reverse_lazy("activities:list")

    def get_queryset(self):
        return Activity.objects.filter(organizer=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, "Activity deleted successfully.")
        return super().form_valid(form)


class JoinActivityView(LoginRequiredMixin, View):
    def post(self, request, pk):
        with transaction.atomic():
            activity = get_object_or_404(
                Activity.objects.select_for_update(),
                pk=pk,
            )
            detail_url = reverse(
                "activities:detail",
                kwargs={"pk": activity.pk},
            )

            if activity.organizer == request.user:
                messages.warning(
                    request,
                    "You are the organizer of this activity.",
                )
                return redirect(detail_url)

            existing = Participation.objects.filter(
                activity=activity,
                user=request.user,
            ).first()

            if existing and existing.status in [
                Participation.Status.PENDING,
                Participation.Status.CONFIRMED,
            ]:
                messages.info(
                    request,
                    "You already have a request or participation for this activity.",
                )
                return redirect(detail_url)

            confirmed_count = activity.participations.filter(
                status=Participation.Status.CONFIRMED
            ).count()

            if confirmed_count >= activity.max_participants:
                messages.error(
                    request,
                    "There are no available spots left for this activity.",
                )
                return redirect(detail_url)

            if existing:
                existing.status = Participation.Status.PENDING
                existing.save(update_fields=["status"])
            else:
                Participation.objects.create(
                    activity=activity,
                    user=request.user,
                    status=Participation.Status.PENDING,
                )

            organizer_id = activity.organizer.pk
            message = f"New participation request for {activity.title}."

            transaction.on_commit(
                lambda: create_notification.delay(organizer_id, message)
            )

            messages.success(
                request,
                "Your participation request has been sent.",
            )

            return redirect(detail_url)


class ApproveParticipationView(LoginRequiredMixin, View):
    def post(self, request, pk, participation_pk):
        with transaction.atomic():
            activity = get_object_or_404(Activity.objects.select_for_update(), pk=pk)
            participation = get_object_or_404(
                Participation.objects.select_for_update(),
                pk=participation_pk,
                activity=activity,
            )
            detail_url = reverse("activities:detail", kwargs={"pk": activity.pk})

            if activity.organizer != request.user:
                messages.error(request, "Only the organizer can approve participation requests.")
                return redirect(detail_url)

            if participation.status != Participation.Status.PENDING:
                messages.warning(request, "Only pending requests can be approved.")
                return redirect(detail_url)

            confirmed_count = activity.participations.filter(
                status=Participation.Status.CONFIRMED
            ).count()
            if confirmed_count >= activity.max_participants:
                messages.error(request, "No available spots left to confirm this participant.")
                return redirect(detail_url)

            participation.status = Participation.Status.CONFIRMED
            participation.save(update_fields=["status"])
            recipient_id = participation.user.pk
            message = f"Your participation in {activity.title} has been approved."
            transaction.on_commit(
                lambda: create_notification.delay(recipient_id, message)
            )
            messages.success(
                request,
                f"Confirmed participation for {participation.user}.",
            )
            return redirect(detail_url)


class CancelParticipationView(LoginRequiredMixin, View):
    def post(self, request, pk):
        with transaction.atomic():
            activity = get_object_or_404(Activity.objects.select_for_update(), pk=pk)
            detail_url = reverse("activities:detail", kwargs={"pk": activity.pk})

            participation = (
                Participation.objects.select_for_update()
                .filter(
                    activity=activity,
                    user=request.user,
                    status__in=[Participation.Status.PENDING, Participation.Status.CONFIRMED],
                )
                .first()
            )

            if participation is None:
                messages.warning(
                    request,
                    "You do not have an active participation request for this activity.",
                )
                return redirect(detail_url)

            participation.status = Participation.Status.CANCELLED
            participation.save(update_fields=["status"])
            messages.info(request, "Your participation has been cancelled.")
            return redirect(detail_url)