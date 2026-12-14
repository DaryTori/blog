from django.db import models


class BlogPost(models.Model):
    """Одна публикация блога.

    Читать записи могут все посетители, а создаёт и редактирует
    их только автор. Постоянный default для owner не задаётся:
    существующие записи получают автора разово в миграции 0002.
    """

    owner = models.ForeignKey(
        # Автор публикации; при удалении пользователя
        # удаляются и все его записи.
        'auth.User',
        on_delete=models.CASCADE,
        verbose_name='Автор',
    )
    title = models.CharField(
        max_length=200,
        verbose_name='Заголовок',
    )
    text = models.TextField(
        verbose_name='Основной текст',
    )
    date_added = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата публикации',
    )

    class Meta:
        verbose_name = 'Публикация'
        verbose_name_plural = 'Публикации'
        # Новые записи — первыми.
        ordering = ['-date_added']

    def __str__(self):
        """Возвращает заголовок публикации."""
        return self.title
