from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse

from .models import Location

User = get_user_model()


class LocationPublicViewsTests(TestCase):

    def test_location_list_view(self):
        response = self.client.get(reverse("locations:list"))

        self.assertEqual(response.status_code, 200)

    def test_location_detail_view(self):
        location = Location.objects.create(
            name="Rila Mountains",
            country="Bulgaria",
        )

        url = reverse("locations:detail", kwargs={"pk": location.pk})
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertIn("location", response.context)
        self.assertEqual(response.context["location"], location)

    def test_location_create_requires_login(self):
        response = self.client.get(reverse("locations:create"))

        self.assertEqual(response.status_code, 302)

    def test_location_update_requires_login(self):
        location = Location.objects.create(
            name="Pirin Mountains",
            country="Bulgaria",
        )

        url = reverse("locations:update", kwargs={"pk": location.pk})
        response = self.client.get(url)

        self.assertEqual(response.status_code, 302)

    def test_location_delete_requires_login(self):
        location = Location.objects.create(
            name="Vitosha Mountain",
            country="Bulgaria",
        )

        url = reverse("locations:delete", kwargs={"pk": location.pk})
        response = self.client.get(url)

        self.assertEqual(response.status_code, 302)


class LocationPermissionTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="regular_hiker",
            password="StrongPass123!",
        )

    def test_user_without_add_location_permission_gets_403(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("locations:create"))

        self.assertEqual(response.status_code, 403)

    def test_user_with_add_location_permission_can_open_create_form(self):
        permission = Permission.objects.get(codename="add_location")
        self.user.user_permissions.add(permission)
        self.client.force_login(self.user)

        response = self.client.get(reverse("locations:create"))

        self.assertEqual(response.status_code, 200)

    def test_user_without_change_location_permission_gets_403(self):
        location = Location.objects.create(
            name="Pirin Mountains",
            country="Bulgaria",
        )
        self.client.force_login(self.user)

        url = reverse("locations:update", kwargs={"pk": location.pk})
        response = self.client.get(url)

        self.assertEqual(response.status_code, 403)

    def test_user_with_change_location_permission_can_open_update_form(self):
        location = Location.objects.create(
            name="Pirin Mountains",
            country="Bulgaria",
        )
        permission = Permission.objects.get(codename="change_location")
        self.user.user_permissions.add(permission)
        self.client.force_login(self.user)

        url = reverse("locations:update", kwargs={"pk": location.pk})
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)

    def test_user_without_delete_location_permission_gets_403(self):
        location = Location.objects.create(
            name="Vitosha Mountain",
            country="Bulgaria",
        )
        self.client.force_login(self.user)

        url = reverse("locations:delete", kwargs={"pk": location.pk})
        response = self.client.get(url)

        self.assertEqual(response.status_code, 403)

    def test_user_with_delete_location_permission_can_open_delete_page(self):
        location = Location.objects.create(
            name="Vitosha Mountain",
            country="Bulgaria",
        )
        permission = Permission.objects.get(codename="delete_location")
        self.user.user_permissions.add(permission)
        self.client.force_login(self.user)

        url = reverse("locations:delete", kwargs={"pk": location.pk})
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)