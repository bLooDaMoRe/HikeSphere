from decimal import Decimal
from django.test import TestCase
from django.urls import reverse
from accounts.models import User
from locations.models import Location
from trails.models import Trail
from .models import Review
from .forms import ReviewForm

class ReviewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="hiker1",
            email="hiker1@example.com",
            password="StrongPassword123!",
        )
        self.other_user = User.objects.create_user(
            username="hiker2",
            email="hiker2@example.com",
            password="StrongPassword123!",
        )
        self.location = Location.objects.create(
            name="Seven Rila Lakes",
            country="Bulgaria",
        )
        self.trail = Trail.objects.create(
            name="Rila Lakes Loop",
            location=self.location,
            distance=Decimal("12.50"),
            difficulty=Trail.Difficulty.MODERATE,
        )
        self.review = Review.objects.create(
            user=self.user,
            trail=self.trail,
            rating=5,
            comment="Great views and well-marked trail.",
        )

    def test_review_list_view(self):
        url = reverse("reviews:list", kwargs={"trail_pk": self.trail.pk})
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.review.comment)

    def test_user_can_create_review(self):
        self.client.login(username="hiker2", password="StrongPassword123!")
        url = reverse("reviews:add", kwargs={"trail_pk": self.trail.pk})

        response = self.client.post(
            url,
            data={
                "rating": 4,
                "comment": "Very scenic route with a steep climb.",
            },
        )

        self.assertEqual(Review.objects.count(), 2)
        self.assertRedirects(
            response,
            reverse("reviews:list", kwargs={"trail_pk": self.trail.pk}),
        )
        created_review = Review.objects.get(user=self.other_user, trail=self.trail)
        self.assertEqual(created_review.rating, 4)
        self.assertEqual(created_review.comment, "Very scenic route with a steep climb.")

    def test_user_cannot_create_duplicate_review(self):
        self.client.login(username="hiker1", password="StrongPassword123!")
        url = reverse("reviews:add", kwargs={"trail_pk": self.trail.pk})

        response = self.client.post(
            url,
            data={
                "rating": 3,
                "comment": "Trying to add a second review for the same trail.",
            },
        )

        self.assertEqual(Review.objects.count(), 1)
        self.assertRedirects(
            response,
            reverse("reviews:list", kwargs={"trail_pk": self.trail.pk}),
        )

    def test_user_can_update_own_review(self):
        self.client.login(username="hiker1", password="StrongPassword123!")
        url = reverse(
            "reviews:update",
            kwargs={"trail_pk": self.trail.pk, "pk": self.review.pk},
        )

        response = self.client.post(
            url,
            data={
                "rating": 3,
                "comment": "Updated comment after a second hike.",
            },
        )

        self.assertRedirects(
            response,
            reverse("reviews:list", kwargs={"trail_pk": self.trail.pk}),
        )
        self.review.refresh_from_db()
        self.assertEqual(self.review.rating, 3)
        self.assertEqual(self.review.comment, "Updated comment after a second hike.")

    def test_user_can_delete_own_review(self):
        self.client.login(username="hiker1", password="StrongPassword123!")
        url = reverse(
            "reviews:delete",
            kwargs={"trail_pk": self.trail.pk, "pk": self.review.pk},
        )

        response = self.client.post(url)

        self.assertRedirects(
            response,
            reverse("reviews:list", kwargs={"trail_pk": self.trail.pk}),
        )
        self.assertFalse(Review.objects.filter(pk=self.review.pk).exists())

    def test_user_cannot_delete_other_users_review(self):
        self.client.login(username="hiker2", password="StrongPassword123!")
        url = reverse(
            "reviews:delete",
            kwargs={"trail_pk": self.trail.pk, "pk": self.review.pk},
        )

        response = self.client.post(url)

        self.assertEqual(response.status_code, 404)
        self.assertTrue(Review.objects.filter(pk=self.review.pk).exists())
