from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from accounts.models import User
from trails.models import Trail


class Review(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="reviews",
    )
    trail = models.ForeignKey(
        Trail,
        on_delete=models.CASCADE,
        related_name="reviews",
    )
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "trail"],
                name="unique_review_user_trail",
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.trail}"