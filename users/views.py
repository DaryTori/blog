from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import redirect, render


def register(request):
    """Регистрирует нового пользователя и сразу выполняет вход."""
    if request.method != 'POST':
        # Выводит пустую форму регистрации.
        form = UserCreationForm()
    else:
        # Обработка заполненной формы.
        form = UserCreationForm(data=request.POST)
        if form.is_valid():
            new_user = form.save()
            # Выполнение входа и перенаправление на главную страницу.
            login(request, new_user)
            messages.success(
                request,
                f'Аккаунт {new_user.username} создан. Добро пожаловать!',
            )
            return redirect('blogs:index')

    # Вывести пустую или недействительную форму (ошибки — без 500).
    context = {'form': form}
    return render(request, 'registration/register.html', context)
