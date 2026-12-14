from django import forms

from .models import BlogPost


class BlogPostForm(forms.ModelForm):
    """Форма создания и редактирования публикации.

    Пользователь редактирует только title и text.
    Поля owner и date_added не включены: автор назначается
    в представлении, дата — моделью.
    """

    class Meta:
        model = BlogPost
        fields = ['title', 'text']
        widgets = {
            'title': forms.TextInput(
                attrs={'placeholder': 'О чём хотите рассказать?'},
            ),
            'text': forms.Textarea(
                attrs={'rows': 8},
            ),
        }
