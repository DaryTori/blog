from django.contrib import admin

from .models import BlogPost


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    """Список публикаций в административном интерфейсе.

    Показывает заголовок, автора, дату добавления; поддерживает
    поиск по заголовку и тексту, фильтры по дате и автору
    (требования раздела «Административный интерфейс» задания).
    """

    list_display = ('title', 'owner', 'date_added')
    search_fields = ('title', 'text')
    list_filter = ('date_added', 'owner')
