# library/forms.py
from django import forms
from .models import UserBook

class UserBookForm(forms.ModelForm):
    class Meta:
        model = UserBook
        fields = ['status', 'rating', 'review_text', 'finished_at']
        widgets = {
            'finished_at': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        status = cleaned_data.get('status')
        rating = cleaned_data.get('rating')

        if status == 'FINISHED' and not rating:
            self.add_error('rating', 'Rating is required when status is Finished.')
        if status != 'FINISHED' and rating:
            self.add_error('rating', 'Rating should be empty unless status is Finished.')
        return cleaned_data
    
# library/forms.py (or wherever you prefer)
from django import forms
from books.models import Book
from library.models import UserBook
from django.core.exceptions import ValidationError

class BookSearchForm(forms.Form):
    """Quick search for existing books"""
    query = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'placeholder': 'Search by title or author...',
            'autofocus': 'autofocus',
        })
    )

class BookCreateForm(forms.ModelForm):
    """Form to add a new book"""
    class Meta:
        model = Book
        fields = ['title', 'author', 'summary', 'cover']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Book title'}),
            'author': forms.TextInput(attrs={'placeholder': 'Author name'}),
            'summary': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Short summary (optional)'}),
            'cover': forms.URLInput(attrs={'placeholder': 'Cover image URL (optional)'}),
        }

class UserBookAddForm(forms.ModelForm):
    """Link book to user + set status/rating/etc."""
    class Meta:
        model = UserBook
        fields = ['status', 'rating', 'review_text', 'finished_at']
        widgets = {
            'status': forms.Select(),
            'rating': forms.NumberInput(attrs={'min': 1, 'max': 5}),
            'review_text': forms.Textarea(attrs={'rows': 4}),
            'finished_at': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        status = cleaned_data.get('status')
        rating = cleaned_data.get('rating')

        if status == 'FINISHED' and not rating:
            self.add_error('rating', 'Rating is required when status is Finished.')
        if status != 'FINISHED' and rating:
            self.add_error('rating', 'Rating should only be set when finished.')
        return cleaned_data