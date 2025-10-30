# Інструкція з налаштування django-ckeditor 6.7.3

Цей гайд допоможе вам інтегрувати **django-ckeditor 6.7.3** у ваш Django проект для редагування постів з підтримкою завантаження зображень.

---

## 📋 Зміст

1. [Встановлення](#встановлення)
2. [Налаштування settings.py](#налаштування-settingspy)
3. [Налаштування URLs](#налаштування-urls)
4. [Оновлення моделі Post](#оновлення-моделі-post)
5. [Міграції бази даних](#міграції-бази-даних)
6. [Збір статичних файлів](#збір-статичних-файлів)
7. [Налаштування CKEditor (опціонально)](#налаштування-ckeditor-опціонально)
8. [Використання в адмін-панелі](#використання-в-адмін-панелі)
9. [Використання у формах](#використання-у-формах)
10. [Відображення контенту в шаблонах](#відображення-контенту-в-шаблонах)
11. [Усунення проблем](#усунення-проблем)

---

## 1. Встановлення

### Крок 1.1: Встановіть пакет

```bash
pip install django-ckeditor==6.7.3
```

### Крок 1.2: Оновіть requirements.txt

Додайте до файлу `requirements.txt`:

```
django-ckeditor==6.7.3
```

---

## 2. Налаштування settings.py

### Крок 2.1: Додайте додатки до INSTALLED_APPS

Відкрийте `blogsite/settings.py` та додайте `ckeditor` і `ckeditor_uploader` до `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Підключення додатку Tailwind
    'tailwind',
    'theme',

    # CKEditor
    'ckeditor',
    'ckeditor_uploader',

    # my app
    'main',
    'accounts'
]
```

### Крок 2.2: Налаштуйте шлях для завантаження файлів

Додайте наступні налаштування в кінець `settings.py`:

```python
# CKEditor Settings
CKEDITOR_UPLOAD_PATH = "uploads/"
CKEDITOR_IMAGE_BACKEND = "pillow"
CKEDITOR_ALLOW_NONIMAGE_FILES = False
```

**Пояснення:**
- `CKEDITOR_UPLOAD_PATH` - відносний шлях до папки для завантажених файлів (всередині `MEDIA_ROOT`)
- `CKEDITOR_IMAGE_BACKEND` - бекенд для обробки зображень
- `CKEDITOR_ALLOW_NONIMAGE_FILES` - дозволяє/забороняє завантаження не-зображень

### Крок 2.3: Переконайтеся, що MEDIA налаштовано

Ваші налаштування `MEDIA_URL` та `MEDIA_ROOT` вже правильно налаштовані:

```python
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
```

---

## 3. Налаштування URLs

Відкрийте `blogsite/urls.py` та додайте URL для CKEditor:

```python
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls), 
    path('ckeditor/', include('ckeditor_uploader.urls')),  # Додайте цей рядок
    path("accounts/", include("accounts.urls", namespace="accounts")),
    path("", include("main.urls", namespace="main"))
]

if settings.DEBUG: 
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += [path("__reload__/", include("django_browser_reload.urls"))]
```

**⚠️ Важливо:** URL `ckeditor/` надає доступ до завантаження та перегляду зображень. За замовчуванням, ці представлення доступні тільки для `@staff_member_required` (адміністраторів).

---

## 4. Оновлення моделі Post

### Крок 4.1: Імпортуйте RichTextUploadingField

Відкрийте `main/models.py` та замініть звичайне `TextField` на `RichTextUploadingField`:

```python
from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from ckeditor_uploader.fields import RichTextUploadingField  # Додайте цей імпорт


class Category(models.Model):
    name = models.CharField(max_length=50, db_index=True, verbose_name="Ім'я категорії")
    slug = models.SlugField(max_length=50, unique=True, verbose_name="Слаг")

    class Meta:
        verbose_name = "Категорія"
        verbose_name_plural = "Категорії"

    def __str__(self):
        return f"{self.name}"

    def get_absolute_url(self):
        return reverse("main:post_list_by_category", args=[self.slug])


class Post(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    title = models.CharField(max_length=100, db_index=True)
    slug = models.SlugField(max_length=100, unique=True)
    image = models.ImageField(upload_to='post_images/%Y/%m/%d', blank=True)
    content = RichTextUploadingField()  # Замініть TextField на RichTextUploadingField
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    views = models.IntegerField(default=0)

    class Meta:
        verbose_name = "Пост"
        verbose_name_plural = "Пости"

    def __str__(self):
        return f"{self.title} - {self.created_at}"

    def get_absolute_url(self):
        return reverse("main:post_detail", args=[self.id, self.slug])
```

**Різниця між полями:**
- `RichTextField` - базове поле без підтримки завантаження файлів
- `RichTextUploadingField` - поле з підтримкою завантаження зображень

---

## 5. Міграції бази даних

Після зміни моделі створіть та застосуйте міграції:

```bash
python manage.py makemigrations
python manage.py migrate
```

---

## 6. Збір статичних файлів

CKEditor потребує статичних файлів (JavaScript, CSS, іконки). Зберіть їх:

```bash
python manage.py collectstatic
```

Це скопіює всі необхідні файли CKEditor до вашої папки `STATIC_ROOT` (`staticfiles/`).

---

## 7. Налаштування CKEditor (опціонально)

Ви можете налаштувати панель інструментів та поведінку CKEditor, додавши `CKEDITOR_CONFIGS` до `settings.py`:

### Базова конфігурація

```python
CKEDITOR_CONFIGS = {
    'default': {
        'toolbar': 'full',
        'height': 300,
        'width': '100%',
    },
}
```

### Конфігурація для блогу (рекомендовано)

```python
CKEDITOR_CONFIGS = {
    'default': {
        'toolbar': 'Custom',
        'toolbar_Custom': [
            ['Bold', 'Italic', 'Underline', 'Strike'],
            ['NumberedList', 'BulletedList', '-', 'Outdent', 'Indent'],
            ['Link', 'Unlink', 'Image'],
            ['Format', 'Font', 'FontSize'],
            ['TextColor', 'BGColor'],
            ['Source', 'RemoveFormat'],
        ],
        'height': 400,
        'width': '100%',
        'extraPlugins': ','.join([
            'uploadimage',
            'image2',
        ]),
    },
}
```

### Розширена конфігурація

```python
CKEDITOR_CONFIGS = {
    'default': {
        'skin': 'moono',
        'toolbar_Custom': [
            {'name': 'document', 'items': ['Source', '-', 'Save', 'Preview', 'Print']},
            {'name': 'clipboard', 'items': ['Cut', 'Copy', 'Paste', 'PasteText', 'PasteFromWord', '-', 'Undo', 'Redo']},
            {'name': 'editing', 'items': ['Find', 'Replace', '-', 'SelectAll']},
            '/',
            {'name': 'basicstyles', 'items': ['Bold', 'Italic', 'Underline', 'Strike', 'Subscript', 'Superscript', '-', 'RemoveFormat']},
            {'name': 'paragraph', 'items': ['NumberedList', 'BulletedList', '-', 'Outdent', 'Indent', '-', 'Blockquote', 'CreateDiv', '-', 'JustifyLeft', 'JustifyCenter', 'JustifyRight', 'JustifyBlock']},
            {'name': 'links', 'items': ['Link', 'Unlink', 'Anchor']},
            {'name': 'insert', 'items': ['Image', 'Table', 'HorizontalRule', 'SpecialChar', 'PageBreak']},
            '/',
            {'name': 'styles', 'items': ['Styles', 'Format', 'Font', 'FontSize']},
            {'name': 'colors', 'items': ['TextColor', 'BGColor']},
            {'name': 'tools', 'items': ['Maximize', 'ShowBlocks']},
        ],
        'toolbar': 'Custom',
        'tabSpaces': 4,
        'extraPlugins': ','.join([
            'uploadimage',
            'div',
            'autolink',
            'autoembed',
            'embedsemantic',
            'autogrow',
            'widget',
            'lineutils',
            'clipboard',
            'dialog',
            'dialogui',
            'elementspath'
        ]),
    }
}
```

---

## 8. Використання в адмін-панелі

CKEditor автоматично інтегрується з Django Admin. Якщо ви використовуєте `RichTextUploadingField` у моделі, він автоматично відобразиться в адмін-панелі.

### Перевірте admin.py

Переконайтеся, що модель `Post` зареєстрована в `main/admin.py`:

```python
from django.contrib import admin
from .models import Post, Category

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'author', 'created_at', 'views']
    list_filter = ['category', 'created_at']
    search_fields = ['title', 'content']
    prepopulated_fields = {'slug': ('title',)}
    date_hierarchy = 'created_at'
    ordering = ['-created_at']

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}
```

Тепер, коли ви відкриєте адмін-панель та створите/редагуєте пост, поле `content` буде відображатися як CKEditor з панеллю інструментів та можливістю завантаження зображень.

---

## 9. Використання у формах

Якщо ви використовуєте форми поза адмін-панеллю, вам потрібно підключити медіа-файли CKEditor.

### Крок 9.1: Створіть форму (якщо потрібно)

```python
# main/forms.py
from django import forms
from .models import Post
from ckeditor_uploader.widgets import CKEditorUploadingWidget

class PostForm(forms.ModelForm):
    content = forms.CharField(widget=CKEditorUploadingWidget())
    
    class Meta:
        model = Post
        fields = ['title', 'slug', 'category', 'image', 'content']
```

### Крок 9.2: Підключіть медіа в шаблоні

У вашому шаблоні додайте:

```html
<form method="post" enctype="multipart/form-data">
    {% csrf_token %}
    {{ form.media }}  <!-- Це підключить всі необхідні CSS та JS файли -->
    {{ form.as_p }}
    <button type="submit">Зберегти</button>
</form>
```

**Альтернативний спосіб (ручне підключення):**

```html
{% load static %}

<script type="text/javascript" src="{% static 'ckeditor/ckeditor-init.js' %}"></script>
<script type="text/javascript" src="{% static 'ckeditor/ckeditor/ckeditor.js' %}"></script>

<form method="post" enctype="multipart/form-data">
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit">Зберегти</button>
</form>
```

---

## 10. Відображення контенту в шаблонах

Коли ви відображаєте HTML-контент з CKEditor у шаблонах, використовуйте фільтр `safe` Django:

```html
<!-- main/templates/main/post_detail.html -->
<div class="post-content">
    {{ post.content|safe }}
</div>
```

**⚠️ Безпека:** Фільтр `safe` вимикає автоматичне екранування HTML. Використовуйте його тільки для контенту, якому ви довіряєте (наприклад, створеного адміністраторами).

---

## 11. Усунення проблем

### Проблема 1: Статичні файли не завантажуються

**Рішення:**
```bash
python manage.py collectstatic --clear
python manage.py collectstatic
```

### Проблема 2: Зображення не завантажуються

**Перевірте:**
1. `MEDIA_URL` та `MEDIA_ROOT` правильно налаштовані
2. URL `ckeditor/` додано до `urls.py`
3. Папка `media/uploads/` має права на запис
4. У режимі DEBUG медіа-файли обслуговуються правильно

### Проблема 3: CKEditor не відображається

**Рішення:**
1. Переконайтеся, що виконали `collectstatic`
2. Перевірте консоль браузера на помилки JavaScript
3. Переконайтеся, що `{{ form.media }}` присутній у шаблоні

### Проблема 4: Помилка доступу при завантаженні зображень

**Рішення:**

За замовчуванням, тільки користувачі з `is_staff=True` можуть завантажувати файли. Якщо потрібно змінити це:

1. Створіть власні представлення в `main/views.py`:
```python
from ckeditor_uploader import views as uploader_views
from django.contrib.auth.decorators import login_required

@login_required
def upload(request):
    return uploader_views.upload(request)

@login_required
def browse(request):
    return uploader_views.browse(request)
```

2. Додайте власні URL:
```python
# main/urls.py
from . import views

urlpatterns = [
    # ... інші URL
    path('ckeditor/upload/', views.upload, name='ckeditor_upload'),
    path('ckeditor/browse/', views.browse, name='ckeditor_browse'),
]
```

---

## 📚 Додаткові налаштування

### Обмеження розміру файлів

```python
# settings.py
CKEDITOR_UPLOAD_MAX_SIZE = 5242880  # 5MB в байтах
```

### Обмеження типів файлів

```python
# settings.py
CKEDITOR_IMAGE_BACKEND = "pillow"
CKEDITOR_ALLOW_NONIMAGE_FILES = False  # Тільки зображення
```

### Організація файлів по датах

```python
# settings.py
CKEDITOR_RESTRICT_BY_DATE = True  # Файли будуть в папках year/month/day
```

### Організація файлів по користувачах

```python
# settings.py
CKEDITOR_RESTRICT_BY_USER = True  # Кожен користувач бачить тільки свої файли
```

---

## 📚 Корисні ресурси

- [Офіційна документація django-ckeditor](https://github.com/django-ckeditor/django-ckeditor)
- [PyPI - django-ckeditor](https://pypi.org/project/django-ckeditor/)
- [Документація CKEditor 4](https://ckeditor.com/docs/ckeditor4/latest/)
- [Django Static Files](https://docs.djangoproject.com/en/stable/howto/static-files/)
- [Django Media Files](https://docs.djangoproject.com/en/stable/topics/files/)

---

## ✅ Чеклист

- [ ] Встановлено `django-ckeditor==6.7.3`
- [ ] Додано `ckeditor` та `ckeditor_uploader` до `INSTALLED_APPS`
- [ ] Налаштовано `CKEDITOR_UPLOAD_PATH` в `settings.py`
- [ ] Додано URL `ckeditor/` до `urls.py`
- [ ] Замінено `TextField` на `RichTextUploadingField` в моделі
- [ ] Виконано міграції (`makemigrations` та `migrate`)
- [ ] Виконано `collectstatic`
- [ ] Перевірено роботу в адмін-панелі
- [ ] Додано `{{ form.media }}` у шаблони форм (якщо потрібно)
- [ ] Використано фільтр `|safe` для відображення контенту

---

**Готово! 🎉** Тепер ви можете використовувати CKEditor для редагування постів у вашому Django блозі.
