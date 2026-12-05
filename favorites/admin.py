from django.contrib import admin
from .models import Favorite


class FavoriteAdmin(admin.ModelAdmin):
    list_display = ("user", "trail", "created_at")
    list_filter = ("created_at",)
    search_fields = ("user__username", "trail__name")
    autocomplete_fields = ("user", "trail")
    readonly_fields = ("created_at",)
    list_select_related = ("user", "trail")


admin.site.register(Favorite, FavoriteAdmin)