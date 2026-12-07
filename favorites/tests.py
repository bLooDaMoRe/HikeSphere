from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from favorites.models import Favorite
from locations.models import Location
from trails.models import Trail

User = get_user_model()


class FavoriteTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="hiker_one",
            password="StrongPass123!",
        )
        self.other_user = User.objects.create_user(
            username="hiker_two",
            password="StrongPass123!",
        )
        self.location = Location.objects.create(
            name="Rila Mountains",
            country="Bulgaria",
        )
        self.trail = Trail.objects.create(
            name="Seven Rila Lakes",
            location=self.location,
            distance=10.5,
            difficulty="moderate",
        )
        self.other_trail = Trail.objects.create(
            name="Malyovitsa Peak",
            location=self.location,
            distance=12.0,
            difficulty="hard",
        )

    def test_user_can_add_trail_to_favorites(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("favorites:add"),
            data={"trail": self.trail.pk},
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Favorite.objects.filter(
                user=self.user,
                trail=self.trail,
            ).exists()
        )

    def test_user_cannot_add_duplicate_favorite(self):
        Favorite.objects.create(
            user=self.user,
            trail=self.trail,
        )
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("favorites:add"),
            data={"trail": self.trail.pk},
        )

        self.assertIn(response.status_code, (200, 302))
        self.assertEqual(
            Favorite.objects.filter(
                user=self.user,
                trail=self.trail,
            ).count(),
            1,
        )

    def test_favorite_list_shows_only_own_favorites(self):
        Favorite.objects.create(user=self.user, trail=self.trail)
        Favorite.objects.create(user=self.other_user, trail=self.other_trail)
        self.client.force_login(self.user)

        response = self.client.get(reverse("favorites:list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.trail.name)
        self.assertNotContains(response, self.other_trail.name)

    def test_user_can_delete_own_favorite(self):
        favorite = Favorite.objects.create(user=self.user, trail=self.trail)
        self.client.force_login(self.user)

        url = reverse("favorites:delete", kwargs={"pk": favorite.pk})

        confirm_response = self.client.get(url)
        self.assertEqual(confirm_response.status_code, 200)
        self.assertContains(confirm_response, self.trail.name)

        delete_response = self.client.post(url)
        self.assertEqual(delete_response.status_code, 302)
        self.assertFalse(Favorite.objects.filter(pk=favorite.pk).exists())

    def test_user_cannot_delete_other_users_favorite(self):
        other_favorite = Favorite.objects.create(
            user=self.other_user,
            trail=self.trail,
        )
        self.client.force_login(self.user)

        url = reverse("favorites:delete", kwargs={"pk": other_favorite.pk})
        response = self.client.post(url)

        self.assertIn(response.status_code, (403, 404))
        self.assertTrue(Favorite.objects.filter(pk=other_favorite.pk).exists())