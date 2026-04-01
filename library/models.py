# library/models.py
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from users.models import User
from books.models import Book
import uuid

class UserBook(models.Model):
    STATUS_CHOICES = [
        ('TBR', 'To Be Read'),
        ('CURRENTLY_READING', 'Currently Reading'),
        ('FINISHED', 'Finished'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    rating = models.PositiveSmallIntegerField(
        null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    review_text = models.TextField(blank=True, null=True)
    added_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'user_books'
        constraints = [
            models.UniqueConstraint(fields=['user', 'book'], name='unique_user_book'),
        ]

    def __str__(self):
        return f"{self.user}'s {self.book} ({self.status})"