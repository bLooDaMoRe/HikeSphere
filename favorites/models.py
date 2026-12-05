from django.db import models
from accounts.models import User
from trails.models import Trail


class Favorite(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="favorites",
    )
    trail = models.ForeignKey(
        Trail,
        on_delete=models.CASCADE,
        related_name="favorites",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "trail"],
                name="unique_favorite_user_trail",
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.trail}"