from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('moderate', 'Moderate'),
        ('hard', 'Hard'),
    ]

    birth_date = models.DateField(
        null=True,
        blank=True
    )

    preferred_difficulty = models.CharField(
        max_length=20,
        choices=DIFFICULTY_CHOICES,
        default='moderate'
    )

    def __str__(self):
        return self.username


class Profile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )
    biography = models.TextField(
        max_length=500,
        blank=True
    )
    location = models.CharField(
        max_length=100,
        blank=True
    )
    profile_picture = models.ImageField(
        upload_to='profiles/',
        blank=True,
        null=True
    )

    def __str__(self):
        return f'{self.user.username} Profile'