# chat/models.py
from django.db import models
from users.models import User
import uuid

# chat/models.py

from django.db import models
from users.models import User
import uuid

class ChatRoom(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user1 = models.ForeignKey(
        User,
        related_name='chatrooms_as_user1',
        on_delete=models.CASCADE,
        db_column='user1_id'
    )
    user2 = models.ForeignKey(
        User,
        related_name='chatrooms_as_user2',
        on_delete=models.CASCADE,
        db_column='user2_id'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'chat_rooms'
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(user1=models.F('user2')),   # ← fixed here
                name='no_self_chat'
            ),
            models.UniqueConstraint(
                fields=['user1', 'user2'],
                name='unique_chat_pair',
                # Note: you still need to normalize user1/user2 ordering in .save()
                # because UniqueConstraint doesn't handle LEAST/GREATEST
            ),
        ]

    def save(self, *args, **kwargs):
        # Ensure consistent ordering so unique constraint works
        if self.user1_id and self.user2_id and str(self.user1_id) > str(self.user2_id):
            self.user1, self.user2 = self.user2, self.user1
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Chat between {self.user1} and {self.user2}"

class Message(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    chatroom = models.ForeignKey(ChatRoom, on_delete=models.CASCADE)
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    is_read = models.BooleanField(default=False)
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'messages'
        ordering = ['sent_at']