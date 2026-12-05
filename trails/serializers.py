from rest_framework import serializers
from locations.models import Location
from .models import Category, Feature, Trail


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "description"]


class FeatureSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feature
        fields = ["id", "name", "description"]


class LocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = ["id", "name", "country", "region", "latitude", "longitude"]


class TrailSerializer(serializers.ModelSerializer):
    location = LocationSerializer()
    categories = CategorySerializer(many=True)
    features = FeatureSerializer(many=True)

    class Meta:
        model = Trail
        fields = [
            "id",
            "name",
            "description",
            "location",
            "distance",
            "duration",
            "difficulty",
            "categories",
            "features",
            "created_at",
        ]