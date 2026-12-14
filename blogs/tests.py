from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import BlogPost


class PostTests(TestCase):
    """Проверки обязательных требований задания."""

    def setUp(self):
        # Два пользователя: автор и «другой».
        self.author = User.objects.create_user(
            username='author', password='SecretPass123',
        )
        self.other = User.objects.create_user(
            username='other', password='OtherSecret123',
        )
        self.post = BlogPost.objects.create(
            owner=self.author,
            title='Первый пост',
            text='Текст первого поста.',
        )
        # Вторая публикация — на минуту новее, для проверки порядка.
        self.newer_post = BlogPost.objects.create(
            owner=self.other,
            title='Второй пост',
            text='Текст второго поста.',
            date_added=timezone.now() + timedelta(minutes=1),
        )
        self.index_url = reverse('blogs:index')
        self.create_url = reverse('blogs:post_create')
        self.edit_url = reverse('blogs:post_edit', args=[self.post.id])
        self.detail_url = reverse('blogs:post_detail', args=[self.post.id])
        self.delete_url = reverse('blogs:post_delete', args=[self.post.id])

    # 1. Порядок публикаций на главной: новые — первыми.
    def test_index_orders_posts_newest_first(self):
        response = self.client.get(self.index_url)
        posts = list(response.context['page_obj'].object_list)
        self.assertEqual(
            [p.title for p in posts],
            ['Второй пост', 'Первый пост'],
        )

    # 2. Отображение пустого состояния.
    def test_index_shows_empty_message_when_no_posts(self):
        BlogPost.objects.all().delete()
        response = self.client.get(self.index_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Публикаций пока нет')

    # 3. Доступность чтения без входа.
    def test_anonymous_can_read_index_and_detail(self):
        response = self.client.get(self.index_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.post.title)
        self.assertContains(response, self.newer_post.title)
        # Отдельная страница тоже публична.
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.post.text)

    # 3b. Аноним не видит ссылок редактирования на главной.
    def test_anonymous_sees_no_edit_link(self):
        response = self.client.get(self.index_url)
        self.assertNotContains(response, self.edit_url)

    # 4. Запрет создания без входа.
    def test_anonymous_cannot_open_create_form(self):
        response = self.client.get(self.create_url)
        self.assertRedirects(
            response,
            reverse('users:login') + '?next=' + self.create_url,
        )

    # 5. Автоматическое назначение автора при создании.
    def test_create_assigns_current_user_as_author(self):
        self.client.force_login(self.author)
        response = self.client.post(
            self.create_url,
            {'title': 'Новый пост', 'text': 'Свежие новости блога.'},
        )
        self.assertRedirects(response, self.index_url)
        post = BlogPost.objects.get(title='Новый пост')
        self.assertEqual(post.owner, self.author)

    # 6. Возможность автора редактировать публикацию.
    def test_author_can_edit_post(self):
        self.client.force_login(self.author)
        response = self.client.post(
            self.edit_url,
            {'title': 'Обновлённый заголовок', 'text': 'Обновлённый текст.'},
        )
        self.assertRedirects(
            response,
            reverse('blogs:post_detail', args=[self.post.id]),
        )
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, 'Обновлённый заголовок')

    # 7. Запрет редактирования чужой публикации.
    def test_other_user_cannot_edit_post(self):
        self.client.force_login(self.other)
        response = self.client.post(
            self.edit_url,
            {'title': 'Взломано', 'text': 'Взломано.'},
        )
        self.assertEqual(response.status_code, 404)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, 'Первый пост')

    # 7b. Ссылка редактирования видна только автору.
    def test_edit_link_shown_only_to_author(self):
        # Автор видит ссылку.
        self.client.force_login(self.author)
        self.assertContains(self.client.get(self.index_url), self.edit_url)
        # Другой пользователь — нет.
        self.client.force_login(self.other)
        self.assertNotContains(self.client.get(self.index_url), self.edit_url)

    # 8. Ответ 404 для отсутствующего ID.
    def test_missing_post_returns_404(self):
        self.client.force_login(self.author)
        response = self.client.get(reverse('blogs:post_edit', args=[99999]))
        self.assertEqual(response.status_code, 404)
        # Публичная страница с несуществующим ID — тоже 404, а не 500.
        response = self.client.get(reverse('blogs:post_detail', args=[99999]))
        self.assertEqual(response.status_code, 404)

    # 9. Корректная регистрация: пользователь создан и сразу вошёл.
    def test_registration_creates_and_logs_in_user(self):
        response = self.client.post(
            reverse('users:register'),
            {
                'username': 'newbie',
                'password1': 'ComplicatedPass2026',
                'password2': 'ComplicatedPass2026',
            },
        )
        self.assertRedirects(response, self.index_url)
        self.assertTrue(User.objects.filter(username='newbie').exists())
        self.assertIn('_auth_user_id', self.client.session)

    # 10. Выход только через POST.
    def test_logout_get_is_rejected(self):
        self.client.force_login(self.author)
        response = self.client.get(reverse('users:logout'))
        self.assertEqual(response.status_code, 405)
        self.assertIn('_auth_user_id', self.client.session)

    def test_logout_post_ends_session(self):
        self.client.force_login(self.author)
        response = self.client.post(reverse('users:logout'))
        self.assertRedirects(response, self.index_url)
        self.assertNotIn('_auth_user_id', self.client.session)


class ExtraSafetyTests(TestCase):
    """Дополнительные проверки защиты."""

    def setUp(self):
        self.author = User.objects.create_user(
            username='author', password='SecretPass123',
        )
        self.other = User.objects.create_user(
            username='other', password='OtherSecret123',
        )
        self.post = BlogPost.objects.create(
            owner=self.author, title='Пост автора',
            text='Текст поста.',
        )
        self.delete_url = reverse('blogs:post_delete', args=[self.post.id])

    def test_delete_of_foreign_post_returns_404(self):
        """Удаление чужой публикации — 404, запись не тронута."""
        self.client.force_login(self.other)
        response = self.client.post(self.delete_url)
        self.assertEqual(response.status_code, 404)
        self.assertTrue(BlogPost.objects.filter(id=self.post.id).exists())

    def test_delete_get_shows_confirmation_only(self):
        """GET-запрос на удаление показывает подтверждение и не удаляет."""
        self.client.force_login(self.author)
        response = self.client.get(self.delete_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Вы действительно хотите удалить')
        self.assertTrue(BlogPost.objects.filter(id=self.post.id).exists())

    def test_delete_post_by_author_removes_record(self):
        """POST-удаление автором удаляет публикацию."""
        self.client.force_login(self.author)
        response = self.client.post(self.delete_url)
        self.assertRedirects(response, reverse('blogs:index'))
        self.assertFalse(BlogPost.objects.filter(id=self.post.id).exists())

    def test_owner_field_cannot_be_changed_via_form(self):
        """Скрытое поле owner в POST не позволяет сменить автора:
        в форме нет поля owner, а представление назначает автора
        только при создании."""
        self.client.force_login(self.other)
        # Попытка «сменить автора» через редактирование чужого поста — 404.
        edit_url = reverse('blogs:post_edit', args=[self.post.id])
        response = self.client.post(
            edit_url,
            {
                'title': 'Захвачено',
                'text': 'Текст.',
                'owner': self.other.id,  # скрытое поле в POST
            },
        )
        self.assertEqual(response.status_code, 404)
        self.post.refresh_from_db()
        self.assertEqual(self.post.owner, self.author)

    def test_empty_title_or_text_shows_form_error(self):
        """Пустые поля дают ошибку формы, а не 500."""
        self.client.force_login(self.author)
        response = self.client.post(
            reverse('blogs:post_create'),
            {'title': '', 'text': ''},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'error')

    def test_search_finds_posts_case_insensitive(self):
        """Поиск работает и не зависит от регистра (кириллица тоже)."""
        BlogPost.objects.create(
            owner=self.author,
            title='Заметка про Джанго',
            text='Осваиваю фреймворк.',
        )
        response = self.client.get(
            reverse('blogs:index') + '?q=джанго',
        )
        titles = [
            p.title for p in response.context['page_obj'].object_list
        ]
        self.assertEqual(titles, ['Заметка про Джанго'])

    def test_pagination_limits_page_size(self):
        """На странице списка не больше POSTS_PER_PAGE записей."""
        from .views import POSTS_PER_PAGE
        for i in range(POSTS_PER_PAGE + 3):
            BlogPost.objects.create(
                owner=self.author,
                title=f'Пост номер {i + 2}',
                text='Текст.',
            )
        response = self.client.get(reverse('blogs:index'))
        self.assertEqual(
            len(response.context['page_obj'].object_list), POSTS_PER_PAGE,
        )
        self.assertEqual(response.context['page_obj'].paginator.num_pages, 2)
