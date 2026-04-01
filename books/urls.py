from django.urls import path
from . import views

urlpatterns = [
    path('book/<uuid:pk>/', views.book_detail, name='book_detail'),
]
