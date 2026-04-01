from django.urls import path
from . import views

name = 'users'

urlpatterns = [
    path('signup/', views.signup, name='signup'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('home/', views.home, name='home'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('profile/<str:username>/', views.profile_view, name='profile'),

    # Follow / Unfollow action (POST or GET – usually POST for safety)
    path('profile/<str:username>/toggle-follow/', views.toggle_follow, name='toggle_follow'),
]
