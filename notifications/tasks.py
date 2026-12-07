from celery import shared_task
from django.contrib.auth import get_user_model

from .models import Notification

User = get_user_model()

@shared_task
def create_notification(recipient_id, message):
    recipient = User.objects.get(pk=recipient_id)

    notification = Notification.objects.create(
        recipient=recipient,
        message=message,
    )

    return notification.pk