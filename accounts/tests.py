
from datetime import date, timedelta

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import Group

from .models import User
from .forms import UserUpdateForm


class RegistrationTests(TestCase):

    def setUp(self):
        self.hikers_group, _ = Group.objects.get_or_create(name="Hikers")

    def test_registration_page_returns_200(self):
        response = self.client.get(reverse("register"))
        self.assertEqual(response.status_code, 200)

    def test_user_can_register(self):
        response = self.client.post(reverse("register"), {
            "username": "testhiker",
            "email": "hiker@example.com",
            "first_name": "Test",
            "last_name": "Hiker",
            "birth_date": "1995-05-10",
            "preferred_difficulty": "easy",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
        })

        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username="testhiker").exists())

    def test_registered_user_is_added_to_hikers_group(self):
        self.client.post(reverse("register"), {
            "username": "newhiker",
            "email": "newhiker@example.com",
            "first_name": "New",
            "last_name": "Hiker",
            "birth_date": "1995-05-10",
            "preferred_difficulty": "easy",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
        })

        user = User.objects.get(username="newhiker")
        self.assertTrue(user.groups.filter(name="Hikers").exists())

    def test_registration_rejects_duplicate_email(self):
        User.objects.create_user(
            username="existinghiker",
            email="same@example.com",
            password="StrongPass123!",
        )

        response = self.client.post(reverse("register"), {
            "username": "anotherhiker",
            "email": "same@example.com",
            "first_name": "Another",
            "last_name": "Hiker",
            "birth_date": "1995-05-10",
            "preferred_difficulty": "easy",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
        })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="anotherhiker").exists())


class ProfileTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="profilehiker",
            email="profile@example.com",
            password="StrongPass123!",
        )

    def test_profile_requires_login(self):
        response = self.client.get(reverse("profile"))
        self.assertEqual(response.status_code, 302)

    def test_logged_in_user_can_view_profile(self):
        self.client.login(
            username="profilehiker",
            password="StrongPass123!",
        )

        response = self.client.get(reverse("profile"))

        self.assertEqual(response.status_code, 200)
        self.assertIn("user_form", response.context)
        self.assertIn("profile_form", response.context)

    def test_user_can_update_profile_information(self):
        self.client.login(
            username="profilehiker",
            password="StrongPass123!",
        )

        response = self.client.post(reverse("profile"), {
            "first_name": "Updated",
            "last_name": "Hiker",
            "email": "updated@example.com",
            "birth_date": "1995-05-10",
            "preferred_difficulty": "easy",
            "biography": "I enjoy hiking.",
            "location": "Sofia",
        })

        self.user.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.user.first_name, "Updated")
        self.assertEqual(self.user.email, "updated@example.com")

    def test_user_update_form_rejects_future_birth_date(self):
        future_date = date.today() + timedelta(days=10)

        form = UserUpdateForm(
            data={
                "first_name": "Test",
                "last_name": "Hiker",
                "email": "profile@example.com",
                "birth_date": future_date,
                "preferred_difficulty": "easy",
            },
            instance=self.user,
        )

        self.assertFalse(form.is_valid())
        self.assertIn("birth_date", form.errors)
