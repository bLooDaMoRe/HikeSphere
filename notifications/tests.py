
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from notifications.models import Notification

User = get_user_model()


class NotificationTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="alice",
            password="password123",
        )
        self.other_user = User.objects.create_user(
            username="bobi",
            password="password123",
        )

        now = timezone.now()

        self.older_unread = Notification.objects.create(
            recipient=self.user,
            message="Older unread notification.",
            is_read=False,
        )
        Notification.objects.filter(pk=self.older_unread.pk).update(
            created_at=now - timedelta(hours=2)
        )
        self.older_unread.refresh_from_db()

        self.newer_read = Notification.objects.create(
            recipient=self.user,
            message="Newer read notification.",
            is_read=True,
        )
        Notification.objects.filter(pk=self.newer_read.pk).update(
            created_at=now - timedelta(hours=1)
        )
        self.newer_read.refresh_from_db()

        self.newest_unread = Notification.objects.create(
            recipient=self.user,
            message="Newest unread notification.",
            is_read=False,
        )
        Notification.objects.filter(pk=self.newest_unread.pk).update(
            created_at=now
        )
        self.newest_unread.refresh_from_db()

        self.other_notification = Notification.objects.create(
            recipient=self.other_user,
            message="Bob private notification.",
            is_read=False,
        )

    def test_notification_list_requires_login(self):
        url = reverse("notifications:list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_notification_list_shows_only_current_user_notifications_ordered_newest_first(self):
        self.client.force_login(self.user)
        url = reverse("notifications:list")

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        notifications = list(response.context["notifications"])

        self.assertEqual(
            notifications,
            [self.newest_unread, self.newer_read, self.older_unread],
        )
        self.assertContains(response, self.newest_unread.message)
        self.assertContains(response, self.newer_read.message)
        self.assertContains(response, self.older_unread.message)
        self.assertNotContains(response, self.other_notification.message)

    def test_notification_list_empty_state(self):
        empty_user = User.objects.create_user(
            username="gosho",
            password="password123",
        )
        self.client.force_login(empty_user)

        response = self.client.get(reverse("notifications:list"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["notifications"]), [])
        self.assertContains(response, "You don't have any notifications yet.")

    def test_mark_read_post_marks_own_notification_as_read(self):
        self.client.force_login(self.user)
        url = reverse(
            "notifications:mark-read",
            kwargs={"pk": self.older_unread.pk},
        )

        response = self.client.post(url)

        self.assertRedirects(response, reverse("notifications:list"))
        self.older_unread.refresh_from_db()
        self.assertTrue(self.older_unread.is_read)

    def test_mark_read_rejects_get_request(self):
        self.client.force_login(self.user)
        url = reverse(
            "notifications:mark-read",
            kwargs={"pk": self.older_unread.pk},
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 405)
        self.older_unread.refresh_from_db()
        self.assertFalse(self.older_unread.is_read)

    def test_user_cannot_mark_another_users_notification_as_read(self):
        self.client.force_login(self.user)
        url = reverse(
            "notifications:mark-read",
            kwargs={"pk": self.other_notification.pk},
        )

        response = self.client.post(url)

        self.assertEqual(response.status_code, 404)
        self.other_notification.refresh_from_db()
        self.assertFalse(self.other_notification.is_read)

    def test_context_processor_unread_count_for_authenticated_and_anonymous_users(self):
        anon_response = self.client.get(reverse("trails:list"))
        self.assertEqual(
            anon_response.context["unread_notifications_count"],
            0,
        )

        self.client.force_login(self.user)

        response = self.client.get(reverse("notifications:list"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.context["unread_notifications_count"],
            2,
        )
        self.assertContains(response, 'class="notification-badge"')

        self.client.post(
            reverse(
                "notifications:mark-read",
                kwargs={"pk": self.older_unread.pk},
            )
        )

        updated_response = self.client.get(reverse("notifications:list"))

        self.assertEqual(updated_response.status_code, 200)
        self.assertEqual(
            updated_response.context["unread_notifications_count"],
            1,
        )
        self.assertContains(updated_response, 'class="notification-badge"')
