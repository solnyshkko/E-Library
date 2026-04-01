# notifications/models.py
from django.db import models
from users.models import User
import uuid

class Notification(models.Model):
    TYPES = [
        ('FOLLOW', 'Follow'),
        ('MESSAGE', 'Message'),
        ('REVIEW', 'Review'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    type = models.CharField(max_length=10, choices=TYPES)
    content = models.TextField()
    link = models.TextField(blank=True, null=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'notifications'