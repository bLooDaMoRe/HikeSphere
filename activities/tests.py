from datetime import timedelta

from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from locations.models import Location
from trails.models import Trail
from .models import Activity, Participation


class ActivityTests(TestCase):

    def setUp(self):
        self.organizer = User.objects.create_user(
            username="organizer",
            email="organizer@example.com",
            password="StrongPass123!",
        )

        self.hiker = User.objects.create_user(
            username="hiker",
            email="hiker@example.com",
            password="StrongPass123!",
        )

        self.location = Location.objects.create(
            name="Rila",
            country="Bulgaria",
        )

        self.trail = Trail.objects.create(
            name="Seven Rila Lakes",
            location=self.location,
            distance=10.5,
            difficulty="moderate",
        )

        self.activity = Activity.objects.create(
            title="Rila Hiking",
            description="A hiking trip in Rila.",
            trail=self.trail,
            organizer=self.organizer,
            start_date=timezone.now() + timedelta(days=10),
            max_participants=5,
        )

    def _grant_activity_permissions(self, user, codenames):
        content_type = ContentType.objects.get_for_model(Activity)
        permissions = Permission.objects.filter(
            content_type=content_type,
            codename__in=codenames,
        )
        user.user_permissions.add(*permissions)

    def test_activity_list_returns_200(self):
        response = self.client.get(reverse("activities:list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Rila Hiking")

    def test_activity_detail_returns_200(self):
        url = reverse(
            "activities:detail",
            kwargs={"pk": self.activity.pk},
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["activity"], self.activity)

    def test_activity_list_does_not_show_past_activities(self):
        Activity.objects.create(
            title="Past Hiking",
            trail=self.trail,
            organizer=self.organizer,
            start_date=timezone.now() - timedelta(days=2),
            max_participants=5,
        )

        response = self.client.get(reverse("activities:list"))

        self.assertContains(response, "Rila Hiking")
        self.assertNotContains(response, "Past Hiking")

    def test_activity_detail_shows_available_spots(self):
        Participation.objects.create(
            activity=self.activity,
            user=self.hiker,
            status=Participation.Status.CONFIRMED,
        )

        url = reverse(
            "activities:detail",
            kwargs={"pk": self.activity.pk},
        )

        response = self.client.get(url)

        self.assertEqual(response.context["confirmed_count"], 1)
        self.assertEqual(response.context["spots_left"], 4)

    def test_user_can_request_participation(self):
        self.client.force_login(self.hiker)

        url = reverse(
            "activities:join",
            kwargs={"pk": self.activity.pk},
        )

        response = self.client.post(url)

        participation = Participation.objects.get(
            activity=self.activity,
            user=self.hiker,
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            participation.status,
            Participation.Status.PENDING,
        )

    def test_organizer_cannot_join_own_activity(self):
        self.client.force_login(self.organizer)

        url = reverse(
            "activities:join",
            kwargs={"pk": self.activity.pk},
        )

        self.client.post(url)

        self.assertFalse(
            Participation.objects.filter(
                activity=self.activity,
                user=self.organizer,
            ).exists()
        )

    def test_organizer_can_approve_participation(self):
        participation = Participation.objects.create(
            activity=self.activity,
            user=self.hiker,
            status=Participation.Status.PENDING,
        )

        self.client.force_login(self.organizer)

        url = reverse(
            "activities:approve_participation",
            kwargs={
                "pk": self.activity.pk,
                "participation_pk": participation.pk,
            },
        )

        response = self.client.post(url)

        participation.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            participation.status,
            Participation.Status.CONFIRMED,
        )

    def test_user_can_cancel_participation(self):
        Participation.objects.create(
            activity=self.activity,
            user=self.hiker,
            status=Participation.Status.CONFIRMED,
        )

        self.client.force_login(self.hiker)

        url = reverse(
            "activities:cancel",
            kwargs={"pk": self.activity.pk},
        )

        response = self.client.post(url)

        participation = Participation.objects.get(
            activity=self.activity,
            user=self.hiker,
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            participation.status,
            Participation.Status.CANCELLED,
        )

    def test_user_cannot_join_activity_twice(self):
        Participation.objects.create(
            activity=self.activity,
            user=self.hiker,
            status=Participation.Status.PENDING,
        )

        self.client.force_login(self.hiker)

        url = reverse("activities:join", kwargs={"pk": self.activity.pk})
        self.client.post(url)

        self.assertEqual(
            Participation.objects.filter(
                activity=self.activity,
                user=self.hiker,
            ).count(),
            1,
        )

    def test_user_cannot_join_full_activity(self):
        self.activity.max_participants = 1
        self.activity.save()

        other_hiker = User.objects.create_user(
            username="otherhiker",
            password="StrongPass123!",
        )

        Participation.objects.create(
            activity=self.activity,
            user=other_hiker,
            status=Participation.Status.CONFIRMED,
        )

        self.client.force_login(self.hiker)

        url = reverse("activities:join", kwargs={"pk": self.activity.pk})
        self.client.post(url)

        self.assertFalse(
            Participation.objects.filter(
                activity=self.activity,
                user=self.hiker,
            ).exists()
        )

    def test_non_organizer_cannot_approve_participation(self):
        participation = Participation.objects.create(
            activity=self.activity,
            user=self.hiker,
            status=Participation.Status.PENDING,
        )

        self.client.force_login(self.hiker)

        url = reverse(
            "activities:approve_participation",
            kwargs={
                "pk": self.activity.pk,
                "participation_pk": participation.pk,
            },
        )

        self.client.post(url)
        participation.refresh_from_db()

        self.assertEqual(
            participation.status,
            Participation.Status.PENDING,
        )

    def test_non_organizer_cannot_update_activity(self):
        self._grant_activity_permissions(self.hiker, ["change_activity"])
        self.client.force_login(self.hiker)

        url = reverse("activities:update", kwargs={"pk": self.activity.pk})
        response = self.client.post(
            url,
            data={
                "title": "Hacked Title",
                "description": self.activity.description,
                "trail": self.trail.pk,
                "start_date": (timezone.now() + timedelta(days=5)).isoformat(),
                "max_participants": 3,
            },
        )

        self.activity.refresh_from_db()
        self.assertEqual(response.status_code, 404)
        self.assertEqual(self.activity.title, "Rila Hiking")

    def test_non_organizer_cannot_delete_activity(self):
        self._grant_activity_permissions(self.hiker, ["delete_activity"])
        self.client.force_login(self.hiker)

        url = reverse("activities:delete", kwargs={"pk": self.activity.pk})
        response = self.client.post(url)

        self.assertEqual(response.status_code, 404)
        self.assertTrue(Activity.objects.filter(pk=self.activity.pk).exists())