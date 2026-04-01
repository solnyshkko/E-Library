from django.shortcuts import render
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from books.models import Book
from library.models import UserBook
from .forms import BookSearchForm, BookCreateForm, UserBookAddForm

@login_required
def add_book(request):
    search_form = BookSearchForm(request.GET or None)
    create_form = BookCreateForm()
    userbook_form = UserBookAddForm()

    existing_books = []
    selected_book = None

    # Step 1: Search for existing books
    if search_form.is_valid():
        query = search_form.cleaned_data['query'].strip()
        if query:
            existing_books = Book.objects.filter(
                Q(title__icontains=query) | Q(author__icontains=query)
            ).order_by('title')[:20]

    # Step 2: User selected an existing book or wants to create new
    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'select_existing':
            book_id = request.POST.get('book_id')
            if book_id:
                selected_book = get_object_or_404(Book, id=book_id)
                userbook_form = UserBookAddForm()

        elif action == 'create_new':
            create_form = BookCreateForm(request.POST)
            if create_form.is_valid():
                selected_book = create_form.save()
                userbook_form = UserBookAddForm()

        elif action == 'add_to_library':
            book_id = request.POST.get('book_id')
            selected_book = get_object_or_404(Book, id=book_id)
            userbook_form = UserBookAddForm(request.POST)

            if userbook_form.is_valid():
                # Check if already in library
                if UserBook.objects.filter(user=request.user, book=selected_book).exists():
                    messages.warning(request, "This book is already in your library.")
                else:
                    userbook = userbook_form.save(commit=False)
                    userbook.user = request.user
                    userbook.book = selected_book
                    userbook.save()
                    messages.success(request, f'"{selected_book.title}" added to your library!')
                    return redirect('home')  # or 'collection', 'library', etc.

    context = {
        'search_form': search_form,
        'create_form': create_form,
        'userbook_form': userbook_form,
        'existing_books': existing_books,
        'selected_book': selected_book,
    }

    return render(request, 'library/add_book.html', context)