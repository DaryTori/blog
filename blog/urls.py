"""
URL configuration for blog project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
"""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    # Главная страница и публикации блога.
    path('', include('blogs.urls')),
    # Регистрация, вход и выход.
    path('users/', include('users.urls')),
]
