"""Определяет схемы URL для пользователей."""
from django.urls import path, include

from . import views

app_name = 'users'

urlpatterns = [
    # Встроенные страницы входа и выхода.
    # В Django 5 LogoutView принимает только метод POST (защита от CSRF).
    path('', include('django.contrib.auth.urls')),
    # Страница регистрации.
    path('register/', views.register, name='register'),
]
