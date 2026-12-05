from django.contrib import admin
from .models import Location


class LocationAdmin(admin.ModelAdmin):
    list_display = ("name", "country", "region", "created_at")
    search_fields = ("name", "country", "region")


admin.site.register(Location, LocationAdmin)