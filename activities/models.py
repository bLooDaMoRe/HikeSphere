from django.db import models
from accounts.models import User
from trails.models import Trail


class Activity(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    trail = models.ForeignKey(
        Trail,
        on_delete=models.CASCADE,
        related_name="activities",
    )
    organizer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="organized_activities",
    )
    start_date = models.DateTimeField()
    max_participants = models.PositiveIntegerField(default=10)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Participation(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        CONFIRMED = "confirmed", "Confirmed"
        CANCELLED = "cancelled", "Cancelled"

    activity = models.ForeignKey(
        Activity,
        on_delete=models.CASCADE,
        related_name="participations",
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="participations",
    )
    joined_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["activity", "user"],
                name="unique_participation_activity_user",
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.activity} ({self.get_status_display()})"