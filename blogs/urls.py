"""Определяет схемы URL для публикаций блога."""
from django.urls import path

from . import views

app_name = 'blogs'

urlpatterns = [
    # Главная страница со всеми публикациями.
    path('', views.index, name='index'),
    # Создание публикации (только после входа).
    path('posts/new/', views.post_create, name='post_create'),
    # Отдельная страница публикации (рекомендация задания).
    path('posts/<int:post_id>/', views.post_detail, name='post_detail'),
    # Редактирование — только автору.
    path('posts/<int:post_id>/edit/', views.post_edit, name='post_edit'),
    # Удаление с подтверждением — только автору (доп. задание).
    path('posts/<int:post_id>/delete/', views.post_delete, name='post_delete'),
]
