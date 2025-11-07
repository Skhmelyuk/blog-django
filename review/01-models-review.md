# Перевірка моделей Django

## 1. Модель Category (main/models.py)

### Код студента:

```python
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
```

### Оцінка: ✅ **9/10** - Відмінно

**Позитивні моменти:**

- ✅ Використано `db_index=True` для оптимізації запитів
- ✅ Правильно налаштовано `verbose_name` українською мовою
- ✅ Реалізовано метод `get_absolute_url()`
- ✅ Використано `SlugField` для SEO-friendly URL

**Недоліки:**

- ⚠️ Зайвий f-string у методі `__str__()` - можна просто `return self.name`

### Правильний варіант:

```python
class Category(models.Model):
    name = models.CharField(
        max_length=50,
        db_index=True,
        verbose_name="Ім'я категорії"
    )
    slug = models.SlugField(
        max_length=50,
        unique=True,
        verbose_name="Слаг"
    )

    class Meta:
        verbose_name = "Категорія"
        verbose_name_plural = "Категорії"
        ordering = ['name']  # Додано сортування

    def __str__(self):
        return self.name  # Без f-string

    def get_absolute_url(self):
        return reverse("main:post_list_by_category", args=[self.slug])
```

---

## 2. Модель Post (main/models.py)

### Код студента:

```python
from unicodedata import category
from django import views
from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse


class Post(models.Model):
  category = models.ForeignKey(Category, on_delete=models.CASCADE)
  title = models.CharField(max_length=100, db_index=True)
  slug = models.SlugField(max_length=100, unique=True)
  image = models.ImageField(upload_to='post_images/%Y/%m/%d', blank=True)
  content = models.TextField(blank=False)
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

### Оцінка: ⚠️ **7/10** - Добре, але є недоліки

**Позитивні моменти:**

- ✅ Правильно використано `ForeignKey` для зв'язків
- ✅ Використано `ImageField` для зображень
- ✅ Додано поля `created_at` та `updated_at`
- ✅ Використано `upload_to` з датою для організації файлів
- ✅ Реалізовано метод `get_absolute_url()`

**Критичні недоліки:**

- ❌ **Невикористовувані імпорти**: `from unicodedata import category` та `from django import views`
- ❌ **Відсутнє ordering** - призводить до попередження при пагінації
- ⚠️ Немає `related_name` для ForeignKey полів
- ⚠️ Немає валідації для поля `views` (може бути від'ємним)

### Правильний варіант:

```python
from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from django.core.validators import MinValueValidator


class Post(models.Model):
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='posts',
        verbose_name='Категорія'
    )
    title = models.CharField(
        max_length=100,
        db_index=True,
        verbose_name='Заголовок'
    )
    slug = models.SlugField(
        max_length=100,
        unique=True,
        verbose_name='Слаг'
    )
    image = models.ImageField(
        upload_to='post_images/%Y/%m/%d',
        blank=True,
        verbose_name='Зображення'
    )
    content = models.TextField(
        blank=False,
        verbose_name='Контент'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата створення'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата оновлення'
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='posts',
        verbose_name='Автор'
    )
    views = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        verbose_name='Перегляди'
    )

    class Meta:
        verbose_name = "Пост"
        verbose_name_plural = "Пости"
        ordering = ['-created_at']  # Додано сортування за датою

    def __str__(self):
        return self.title  # Спрощено

    def get_absolute_url(self):
        return reverse("main:post_detail", args=[self.id, self.slug])

    def increment_views(self):
        """Метод для безпечного збільшення переглядів"""
        self.views += 1
        self.save(update_fields=['views'])
```

---

## 3. Модель Comment (comments/models.py)

### Код студента:

```python
from django.db import models
from django.contrib.auth.models import User
from main.models import Post

class Comment(models.Model):
  post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments', verbose_name='Пост')
  author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Автор')
  content = models.TextField(max_length=500, verbose_name='Текст коментаря')
  created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата створення')
  updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата оновлення')
  is_active = models.BooleanField(default=True, verbose_name='Активний')

  class Meta:
    verbose_name = 'Коментар'
    verbose_name_plural = 'Коментарі'
    ordering = ['-created_at']

  def __str__(self):
    return f'Коментар від {self.author.username} до {self.post.title}'
```

### Оцінка: ✅ **9/10** - Відмінно

**Позитивні моменти:**

- ✅ Правильно використано `related_name='comments'`
- ✅ Додано поле `is_active` для модерації
- ✅ Правильно налаштовано `ordering`
- ✅ Всі поля мають `verbose_name`
- ✅ Інформативний метод `__str__()`

**Незначні недоліки:**

- ⚠️ Немає `related_name` для автора
- ⚠️ Можна додати валідацію мінімальної довжини коментаря

### Правильний варіант:

```python
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinLengthValidator
from main.models import Post


class Comment(models.Model):
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Пост'
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='comments',  # Додано related_name
        verbose_name='Автор'
    )
    content = models.TextField(
        max_length=500,
        validators=[MinLengthValidator(3)],  # Додано валідацію
        verbose_name='Текст коментаря'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата створення'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата оновлення'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='Активний'
    )

    class Meta:
        verbose_name = 'Коментар'
        verbose_name_plural = 'Коментарі'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),  # Додано індекс
            models.Index(fields=['post', 'is_active']),
        ]

    def __str__(self):
        return f'Коментар від {self.author.username} до {self.post.title}'
```

---

## 4. Модель Profile (accounts/models.py)

### Код студента:

```python
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(max_length=500, blank=True, verbose_name='Про себе')
    avatar = models.ImageField(upload_to='avatar/', blank=True, null=True, verbose_name='Аватар')
    birth_date = models.DateField(null=True, blank=True, verbose_name="Дата народження")
    location = models.CharField(max_length=50, blank=True, verbose_name='Місто')
    website = models.URLField(blank=True, verbose_name='Веб сайт')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name='Профіль'
        verbose_name_plural='Профілі'

    def __str__(self):
        return f"Профіль {self.user.username}"

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()
```

### Оцінка: ✅ **8/10** - Дуже добре

**Позитивні моменти:**

- ✅ Правильно використано `OneToOneField`
- ✅ Використано сигнали для автоматичного створення профілю
- ✅ Всі поля мають `verbose_name`
- ✅ Правильно налаштовано `blank=True` для необов'язкових полів

**Недоліки:**

- ⚠️ Немає `related_name` для `user`
- ⚠️ Можна додати валідацію для дати народження
- ⚠️ Пробіли в Meta class

### Правильний варіант:

```python
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.validators import URLValidator
from datetime import date


class Profile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'  # Додано related_name
    )
    bio = models.TextField(
        max_length=500,
        blank=True,
        verbose_name='Про себе'
    )
    avatar = models.ImageField(
        upload_to='avatar/',
        blank=True,
        null=True,
        verbose_name='Аватар'
    )
    birth_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Дата народження"
    )
    location = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='Місто'
    )
    website = models.URLField(
        blank=True,
        verbose_name='Веб сайт',
        validators=[URLValidator()]
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата створення'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата оновлення'
    )

    class Meta:
        verbose_name = 'Профіль'
        verbose_name_plural = 'Профілі'
        ordering = ['-created_at']

    def __str__(self):
        return f"Профіль {self.user.username}"

    def clean(self):
        """Валідація дати народження"""
        from django.core.exceptions import ValidationError
        if self.birth_date and self.birth_date > date.today():
            raise ValidationError('Дата народження не може бути в майбутньому')

    @property
    def age(self):
        """Обчислення віку"""
        if self.birth_date:
            today = date.today()
            return today.year - self.birth_date.year - (
                (today.month, today.day) < (self.birth_date.month, self.birth_date.day)
            )
        return None


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Автоматичне створення профілю при реєстрації"""
    if created:
        Profile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Автоматичне збереження профілю"""
    if hasattr(instance, 'profile'):
        instance.profile.save()
```

---

## Загальні рекомендації для моделей

### 1. **Використовуйте related_name**

Завжди додавайте `related_name` до ForeignKey та OneToOneField для зручного зворотного доступу.

### 2. **Додавайте ordering**

Завжди визначайте `ordering` у Meta класі для передбачуваної поведінки QuerySet.

### 3. **Використовуйте валідатори**

Додавайте валідатори на рівні моделі для забезпечення цілісності даних.

### 4. **Додавайте індекси**

Використовуйте `db_index=True` або `indexes` у Meta для оптимізації запитів.

### 5. **Пишіть методи моделі**

Додавайте корисні методи для бізнес-логіки (наприклад, `increment_views()`).

### 6. **Документуйте код**

Додавайте docstrings до методів та класів.

---

## Підсумок по моделям

| Модель   | Оцінка | Основні проблеми                             |
| -------- | ------ | -------------------------------------------- |
| Category | 9/10   | Зайвий f-string                              |
| Post     | 7/10   | Невикористовувані імпорти, відсутнє ordering |
| Comment  | 9/10   | Немає related_name для автора                |
| Profile  | 8/10   | Немає related_name, валідації дати           |

**Загальна оцінка моделей: 8.25/10** - Дуже добре
