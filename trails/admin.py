from django.contrib import admin
from .models import Category, Feature, Trail


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "created_at")
    search_fields = ("name",)


@admin.register(Feature)
class FeatureAdmin(admin.ModelAdmin):
    list_display = ("name", "created_at")
    search_fields = ("name",)


@admin.register(Trail)
class TrailAdmin(admin.ModelAdmin):
    list_display = ("name", "location", "difficulty", "distance", "duration", "created_at")
    list_filter = ("difficulty", "location", "categories", "features")
    search_fields = ("name", "description", "location__name")
    autocomplete_fields = ("location",)
    filter_horizontal = ("categories", "features")
    readonly_fields = ("created_at",)
    list_select_related = ("location",)