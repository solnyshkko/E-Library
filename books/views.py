from django.shortcuts import render
from django.shortcuts import render, get_object_or_404
from .models import Book

def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    context = {
        'book': book,
        # Optional: add user's status if logged in
        'userbook': None,
    }
    if request.user.is_authenticated:
        context['userbook'] = book.userbook_set.filter(user=request.user).first()
    
    return render(request, 'books/book_detail.html', context)