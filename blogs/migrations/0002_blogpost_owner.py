from django.db import migrations, models
import django.db.models.deletion


def set_owner_for_existing_posts(apps, schema_editor):
    """Назначает существующим публикациям первого пользователя.

    Выполняется один раз при применении миграции: разовое значение
    для старых строк, а не постоянный default в модели.
    """
    BlogPost = apps.get_model('blogs', 'BlogPost')
    User = apps.get_model('auth', 'User')
    first_user = User.objects.order_by('id').first()
    if first_user is not None:
        BlogPost.objects.filter(owner__isnull=True).update(owner=first_user)


def unset_owner(apps, schema_editor):
    """Обратная миграция: поле снова может быть пустым."""
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('blogs', '0001_initial'),
    ]

    operations = [
        # Шаг 1: добавить поле владельца как необязательное.
        migrations.AddField(
            model_name='blogpost',
            name='owner',
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                to='auth.user',
                verbose_name='Автор',
            ),
        ),
        # Шаг 2: назначить автора существующим публикациям.
        migrations.RunPython(set_owner_for_existing_posts, unset_owner),
        # Шаг 3: сделать поле обязательным для новых записей.
        migrations.AlterField(
            model_name='blogpost',
            name='owner',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                to='auth.user',
                verbose_name='Автор',
            ),
        ),
    ]
