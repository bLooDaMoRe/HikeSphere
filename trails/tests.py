from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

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


class TrailListViewTests(TestCase):

    def setUp(self):
        self.rila = Location.objects.create(
            name="Rila",
            country="Bulgaria",
        )
        self.pirin = Location.objects.create(
            name="Pirin",
            country="Bulgaria",
        )

        self.easy_short = Trail.objects.create(
            name="Banderitsa Meadow",
            location=self.pirin,
            distance=4.0,
            difficulty="easy",
        )
        self.hard_long = Trail.objects.create(
            name="Musala Peak",
            location=self.rila,
            distance=18.5,
            difficulty="hard",
        )
        self.easy_long = Trail.objects.create(
            name="Seven Lakes Panorama",
            location=self.rila,
            distance=11.0,
            difficulty="easy",
        )
        self.moderate_mid = Trail.objects.create(
            name="Vihren Ridge",
            location=self.pirin,
            distance=9.2,
            difficulty="moderate",
        )

    def test_trail_list_filters_by_difficulty(self):
        response = self.client.get(reverse("trails:list"), {"difficulty": "easy"})

        self.assertEqual(response.status_code, 200)
        trails = list(response.context["trails"])
        self.assertEqual(trails, [self.easy_short, self.easy_long])
        self.assertContains(response, self.easy_short.name)
        self.assertContains(response, self.easy_long.name)
        self.assertNotContains(response, self.hard_long.name)
        self.assertNotContains(response, self.moderate_mid.name)

    def test_trail_list_filters_by_location(self):
        response = self.client.get(reverse("trails:list"), {"location": self.rila.pk})

        self.assertEqual(response.status_code, 200)
        trails = list(response.context["trails"])
        self.assertEqual(trails, [self.hard_long, self.easy_long])
        self.assertNotContains(response, self.easy_short.name)
        self.assertNotContains(response, self.moderate_mid.name)

    def test_trail_list_sorts_by_name(self):
        response = self.client.get(reverse("trails:list"), {"sort": "name"})

        self.assertEqual(response.status_code, 200)
        trails = list(response.context["trails"])
        self.assertEqual(
            [trail.name for trail in trails],
            sorted([trail.name for trail in trails]),
        )

    def test_trail_list_sorts_by_distance_ascending(self):
        response = self.client.get(reverse("trails:list"), {"sort": "distance"})

        self.assertEqual(response.status_code, 200)
        trails = list(response.context["trails"])
        self.assertEqual(trails[0], self.easy_short)
        self.assertEqual(
            [trail.distance for trail in trails],
            sorted([trail.distance for trail in trails]),
        )

    def test_trail_list_sorts_by_distance_descending(self):
        response = self.client.get(reverse("trails:list"), {"sort": "-distance"})

        self.assertEqual(response.status_code, 200)
        trails = list(response.context["trails"])
        self.assertEqual(trails[0], self.hard_long)
        self.assertEqual(
            [trail.distance for trail in trails],
            sorted([trail.distance for trail in trails], reverse=True),
        )

    def test_trail_list_combines_filters_and_sorting(self):
        response = self.client.get(
            reverse("trails:list"),
            {"difficulty": "easy", "sort": "-distance"},
        )

        self.assertEqual(response.status_code, 200)
        trails = list(response.context["trails"])
        self.assertEqual(trails, [self.easy_long, self.easy_short])

    def test_trail_list_invalid_sort_uses_name(self):
        response = self.client.get(reverse("trails:list"), {"sort": "invalid_field"})

        self.assertEqual(response.status_code, 200)
        trails = list(response.context["trails"])
        self.assertEqual(
            [trail.name for trail in trails],
            sorted([trail.name for trail in trails]),
        )