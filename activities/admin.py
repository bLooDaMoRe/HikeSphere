from django.contrib import admin
from .models import Activity, Participation


class ActivityAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "trail",
        "organizer",
        "start_date",
        "max_participants",
        "confirmed_count",
        "created_at",
    )
    list_filter = ("start_date", "trail__location", "trail")
    search_fields = ("title", "description", "trail__name", "organizer__username")
    autocomplete_fields = ("trail", "organizer")
    date_hierarchy = "start_date"
    readonly_fields = ("created_at",)
    list_select_related = ("trail", "organizer")

    @admin.display(description="Потвърдени")
    def confirmed_count(self, obj):
        return obj.participations.filter(status=Participation.Status.CONFIRMED).count()


class ParticipationAdmin(admin.ModelAdmin):
    list_display = ("user", "activity", "status", "joined_at")
    list_filter = ("status", "joined_at")
    search_fields = ("user__username", "activity__title")
    autocomplete_fields = ("user", "activity")
    list_editable = ("status",)
    readonly_fields = ("joined_at",)
    list_select_related = ("user", "activity")


admin.site.register(Activity, ActivityAdmin)
admin.site.register(Participation, ParticipationAdmin)