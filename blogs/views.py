from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BlogPostForm
from .models import BlogPost

# Сколько публикаций показывать на одной странице.
POSTS_PER_PAGE = 5


def index(request):
    """Домашняя страница: все публикации, новые — первыми.

    Читать может каждый посетитель. Дополнительно (раздел
    «Дополнительные задания»): поиск и пагинация.
    """
    posts = BlogPost.objects.order_by('-date_added')

    # Поиск по заголовку и тексту — на стороне Python:
    # SQLite icontains не учитывает регистр кириллицы.
    query = request.GET.get('q', '').strip()
    if query:
        query_lower = query.lower()
        posts = [
            post for post in posts
            if query_lower in post.title.lower()
            or query_lower in post.text.lower()
        ]

    # Пагинация (работает и с queryset, и со списком после поиска).
    paginator = Paginator(posts, POSTS_PER_PAGE)
    page_obj = paginator.get_page(request.GET.get('page', 1))

    context = {
        'page_obj': page_obj,
        'query': query,
    }
    return render(request, 'blogs/index.html', context)


def post_detail(request, post_id):
    """Отдельная страница одной публикации (рекомендация задания).

    Чтение публично для всех; кнопка редактирования
    показывается только автору.
    """
    post = get_object_or_404(BlogPost, id=post_id)
    context = {'post': post}
    return render(request, 'blogs/post_detail.html', context)


@login_required
def post_create(request):
    """Создаёт публикацию; автором всегда становится текущий пользователь."""
    if request.method != 'POST':
        # Выводит пустую форму.
        form = BlogPostForm()
    else:
        form = BlogPostForm(data=request.POST)
        if form.is_valid():
            new_post = form.save(commit=False)
            # Поле owner недоступно в форме: назначаем вручную.
            new_post.owner = request.user
            new_post.save()
            messages.success(
                request, f'Публикация «{new_post.title}» создана.',
            )
            return redirect('blogs:index')

    # Пустая или недействительная форма (ошибки — без 500).
    context = {'form': form, 'is_new': True}
    return render(request, 'blogs/post_form.html', context)


@login_required
def post_edit(request, post_id):
    """Редактирует публикацию; доступно только её автору."""
    # Чужая или несуществующая публикация — 404, а не 500.
    post = get_object_or_404(BlogPost, id=post_id, owner=request.user)
    if request.method != 'POST':
        form = BlogPostForm(instance=post)
    else:
        form = BlogPostForm(instance=post, data=request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request, f'Публикация «{post.title}» обновлена.',
            )
            return redirect('blogs:post_detail', post_id=post.id)

    context = {'form': form, 'post': post}
    return render(request, 'blogs/post_form.html', context)


@login_required
def post_delete(request, post_id):
    """Удаляет публикацию после подтверждения (доп. задание).

    GET только показывает страницу подтверждения;
    само удаление выполняется исключительно POST-запросом.
    """
    post = get_object_or_404(BlogPost, id=post_id, owner=request.user)
    if request.method == 'POST':
        title = post.title
        post.delete()
        messages.success(request, f'Публикация «{title}» удалена.')
        return redirect('blogs:index')

    # GET: страница с подтверждением, ничего не удаляем.
    context = {'post': post}
    return render(request, 'blogs/post_confirm_delete.html', context)
