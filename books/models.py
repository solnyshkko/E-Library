# books/models.py
from django.db import models
import uuid

class Book(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.TextField()
    author = models.TextField()
    summary = models.TextField(blank=True, null=True)
    cover = models.TextField(blank=True, null=True)  # URL or path
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'books'

    def __str__(self):
        return f"{self.title} — {self.author}"