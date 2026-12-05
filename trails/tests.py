from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from locations.models import Location
from trails.models import Trail


class TrailAPITests(APITestCase):

    def test_trail_list_returns_200(self):
        url = reverse("trails:api-list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_trail_list_filters_by_difficulty(self):
        url = reverse("trails:api-list")
        response = self.client.get(url, {"difficulty": "easy"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_trail_list_filters_by_location(self):
        url = reverse("trails:api-list")
        response = self.client.get(url, {"location": 1})

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_trail_list_returns_only_trails_from_selected_location(self):
        location_one = Location.objects.create(
            name="Rila",
            country="Bulgaria",
        )

        location_two = Location.objects.create(
            name="Pirin",
            country="Bulgaria",
        )

        Trail.objects.create(
            name="Seven Rila Lakes",
            location=location_one,
            distance=10.5,
            difficulty="moderate",
        )

        Trail.objects.create(
            name="Vihren",
            location=location_two,
            distance=8.0,
            difficulty="hard",
        )

        url = reverse("trails:api-list")
        response = self.client.get(url, {"location": location_one.id})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["name"], "Seven Rila Lakes")

    def test_trail_detail_returns_correct_trail(self):
        location = Location.objects.create(
            name="Rila",
            country="Bulgaria",
        )

        trail = Trail.objects.create(
            name="Seven Rila Lakes",
            location=location,
            distance=10.5,
            difficulty="moderate",
        )

        url = reverse("trails:api-detail", kwargs={"pk": trail.pk})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Seven Rila Lakes")
        self.assertEqual(response.data["difficulty"], "moderate")

    def test_trail_detail_returns_404_for_missing_trail(self):
        url = reverse("trails:api-detail", kwargs={"pk": 99999})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_trail_list_returns_only_easy_trails(self):
        location = Location.objects.create(
            name="Rila",
            country="Bulgaria",
        )

        Trail.objects.create(
            name="Easy Trail",
            location=location,
            distance=5.0,
            difficulty="easy",
        )

        Trail.objects.create(
            name="Hard Trail",
            location=location,
            distance=15.0,
            difficulty="hard",
        )

        url = reverse("trails:api-list")
        response = self.client.get(url, {"difficulty": "easy"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["name"], "Easy Trail")