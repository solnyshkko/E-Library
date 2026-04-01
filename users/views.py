from time import timezone
from django.http import HttpResponseRedirect
from django.shortcuts import render
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from .models import User, Follow, Note  # adjust imports
from books.models import Book
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import ProfileEditForm, SignUpForm, LoginForm
from django.utils import timezone as tz   # ← renamed import to avoid shadowing
from library.models import UserBook

def signup(request):
    if request.user.is_authenticated:
        return redirect('home')  # or wherever you want

    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Optional: auto-login right after signup
            login(request, user)
            messages.success(request, "Account created successfully! Welcome!")
            return redirect('home')  # or 'profile' / 'library'
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = SignUpForm()

    return render(request, 'users/signup.html', {'form': form})


def user_login(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = LoginForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, "Logged in successfully!")
            return redirect('home')  # or request.GET.get('next', 'home')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = LoginForm()

    return render(request, 'users/signin.html', {'form': form})


def user_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('home')  # or 'login'


@login_required
def profile_view(request, username):
    profile = get_object_or_404(User, username=username)
    
    # Visibility check (basic)
    if profile.library_visibility == 'PRIVATE' and request.user != profile:
        messages.warning(request, "This profile is private.")
        # Or redirect: return redirect('home')

    active_tab = request.GET.get('tab', 'collection')
    user_books = profile.userbook_set.select_related('book')

    context = {
        'profile': profile,
        'active_tab': active_tab,
        'is_following': False,
        'followers_count': profile.followers.count(),
        'following_count': profile.following.count(),
        'stats': {
            'total_books': user_books.count(),
            'reading_now': user_books.filter(status='CURRENTLY_READING').count(),
            'finished': user_books.filter(status='FINISHED').count(),
            'wishlist': user_books.filter(status='TBR').count(),
        },
        'can_edit': request.user == profile,  # ← new: show edit button only to owner
    }

    if request.user.is_authenticated:
        context['is_following'] = profile.followers.filter(follower=request.user).exists()

    # Tab content...
    if active_tab == 'collection':
        context['books'] = user_books.order_by('-added_at')[:12]
    elif active_tab == 'reading':
        context['reading_books'] = user_books.filter(status='CURRENTLY_READING').order_by('-added_at')[:10]
    elif active_tab == 'notes':
        # Placeholder — replace with real query when you have Note model
        context['notes'] = []  # or Note.objects.filter(user=profile).order_by('-created_at')[:6]
    elif active_tab == 'wishlist':
        context['wishlist_books'] = user_books.filter(status='TBR').order_by('-added_at')[:12]

    return render(request, 'users/profile.html', context)

@login_required
def toggle_follow(request, username):
    profile = get_object_or_404(User, username=username)
    if profile == request.user:
        return HttpResponseRedirect(reverse('profile', args=[username]))

    follow, created = Follow.objects.get_or_create(
        follower=request.user,
        following=profile
    )
    if not created:
        follow.delete()

    return HttpResponseRedirect(reverse('profile', args=[username]))


@login_required
def home(request):
    user = request.user

    # Get User's personal books via UserBook
    user_books = user.userbook_set.select_related('book').all()

    # Stats — using your actual status choices
    stats = {
        'total_books': user_books.count(),
        'reading':     user_books.filter(status='CURRENTLY_READING').count(),
        'finished':    user_books.filter(status='FINISHED').count(),
        'wishlist':    user_books.filter(status='TBR').count(),
    }

    # Continue Reading (currently reading, most recent first)
    currently_reading = user_books.filter(
        status='CURRENTLY_READING'
    ).select_related('book').order_by('-added_at')[:8]

    # Recently Added (any status, most recent first)
    recent_books = user_books.select_related('book').order_by('-added_at')[:6]

    # Recent Notes — placeholder until you implement notes
    recent_notes = []  

    context = {
        'stats': stats,
        'currently_reading': currently_reading,
        'recent_books': recent_books,
        'recent_notes': recent_notes,
        'current_year': tz.now().year,          # ← using renamed import
        'user': user,
    }

    return render(request, 'users/home.html', context)

@login_required
def edit_profile(request):
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('profile', username=request.user.username)
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = ProfileEditForm(instance=request.user)

    return render(request, 'users/edit_profile.html', {'form': form})